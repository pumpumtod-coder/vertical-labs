"""Клиент Dropbox API v2. Python 3.10+ с Tk. Секреты на диск не записываются."""
import base64, hashlib, json, os, secrets, webbrowser
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from tkinter import Tk, ttk, messagebox, simpledialog, filedialog, Text, END

TITLE = 'Клуб «Вертикаль»'
SIDE = 1 == 1

def send(url, headers, data, binary=False):
    try:
        with urlopen(Request(url, data, headers),timeout=30) as reply:
            return reply.read() if binary else json.load(reply)
    except HTTPError as e:
        msg=e.read().decode(errors="replace")
        try:
            j=json.loads(msg)
            msg=j.get('error_summary') or j.get('error_description') or str(j.get('error'))
        except ValueError: pass
        raise RuntimeError(f"HTTP {e.code} — {msg[:240]}") from None

class Dropbox:
    def __init__(self, token):
        self.token=token

    def call(self,route,arg=None,data=None):
        headers={"Authorization":"Bearer "+self.token}
        if route in ("files/upload","files/download"):
            headers["Dropbox-API-Arg"]=json.dumps(arg,ensure_ascii=True)
            if data is not None: headers["Content-Type"]="application/octet-stream"
            else: headers["Content-Type"]=""
            return send("https://content.dropboxapi.com/2/"+route,headers,
                        data if data is not None else b"",route=="files/download")
        headers["Content-Type"]="application/json"
        return send("https://api.dropboxapi.com/2/"+route,headers,json.dumps(arg).encode())

    def listing(self,path,recursive=False):
        r=self.call("files/list_folder",{"path":path,"recursive":recursive})
        entries=r["entries"]
        while r.get("has_more"):
            r=self.call("files/list_folder/continue",{"cursor":r["cursor"]})
            entries.extend(r["entries"])
        return entries

    def search(self,query):
        r=self.call("files/search_v2",{"query":query,"options":{"filename_only":True}})
        rows=r["matches"]
        while r.get("has_more"):
            r=self.call("files/search/continue_v2",{"cursor":r["cursor"]})
            rows.extend(r["matches"])
        hits=[row["metadata"]["metadata"] for row in rows if row["metadata"][".tag"]=="metadata"]
        if hits:return hits
        # Индекс поиска обновляется с задержкой после загрузки.
        return [row for row in self.listing("",True) if query.casefold() in row["name"].casefold()]

    def links(self,path=None):
        r=self.call("sharing/list_shared_links",{"path":path,"direct_only":True} if path else {})
        rows=r["links"]
        while r.get("has_more") and r.get("cursor"):
            r=self.call("sharing/list_shared_links",{"cursor":r["cursor"]})
            rows.extend(r["links"])
        return rows

    def share(self,path):
        old=self.links(path)
        if old: return old[0]["url"]
        return self.call("sharing/create_shared_link_with_settings",{"path":path})["url"]

    def profile(self):
        who=self.call("users/get_current_account")
        space=self.call("users/get_space_usage")
        alloc=space["allocation"]
        total=alloc.get("allocated",alloc.get("individual_allocated"))
        return {"Занято, байт":space["used"],"Свободно, байт":max(0,total-space["used"]) if total is not None else "нет данных",
                "Профиль":who,"Место":space}

    def upload(self,path,blob,overwrite=False):
        if len(blob)>150000000: raise ValueError("Размер файла превышает 150 МБ")
        return self.call("files/upload",{"path":path,"mode":"overwrite" if overwrite else "add"},blob)

def login(key=None,opener=webbrowser.open):
    from http.server import HTTPServer,BaseHTTPRequestHandler
    from urllib.parse import urlparse,parse_qs
    from time import monotonic
    keyfile=Path(__file__).with_name("app_key.txt")
    if not key and keyfile.exists(): key=keyfile.read_text(encoding="utf-8-sig").strip()
    if not key:key=simpledialog.askstring("Dropbox","Публичный App key")
    if not key:return
    verifier=secrets.token_urlsafe(55)
    state=secrets.token_urlsafe(30)
    challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    redirect="http://localhost:47826/callback"
    result={}
    class Callback(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            u=urlparse(self.path)
            params=parse_qs(u.query)
            if u.path!="/callback" or params.get("state")!=[state]:
                self.send_error(404)
                return
            result.update(params)
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Cache-Control","no-store")
            self.send_header("Referrer-Policy","no-referrer")
            self.end_headers()
            message="Код получен. Вернитесь в программу." if "code" in params else "Доступ не предоставлен"
            self.wfile.write(("<title>Dropbox</title><p>"+message+"</p><script>history.replaceState(null,'','/done')</script>").encode())
    with HTTPServer(("127.0.0.1",47826),Callback) as server:
        server.timeout=1
        opener("https://www.dropbox.com/oauth2/authorize?"+urlencode(dict(client_id=key.strip(),response_type="code",
            code_challenge=challenge,code_challenge_method="S256",state=state,redirect_uri=redirect)))
        end=monotonic()+240
        while not result and monotonic()<end:server.handle_request()
    if "code" not in result:raise RuntimeError("Вход отменён или истекло время ожидания.")
    data=urlencode(dict(code=result["code"][0],grant_type="authorization_code",code_verifier=verifier,client_id=key.strip(),redirect_uri=redirect)).encode()
    return Dropbox(send("https://api.dropboxapi.com/oauth2/token",{"Content-Type":"application/x-www-form-urlencoded"},data)["access_token"])


def ui():
    root=Tk()
    root.title(TITLE+" — Dropbox")
    root.geometry("1000x660")
    root.minsize(890,600)
    style=ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview",rowheight=27)
    style.configure("TButton",padding=5)
    heading=ttk.Label(root,text=TITLE+"     /     Войдите в Dropbox",font=("Segoe UI",15,"bold"),padding=12)
    heading.pack(fill="x")
    bar=ttk.Frame(root,padding=6)
    bar.pack(side="left" if SIDE else "top",fill="y" if SIDE else "x")
    main=ttk.Frame(root,padding=8)
    main.pack(fill="both",expand=True)
    table=ttk.Treeview(main,columns=("name","type","size"),show="headings",selectmode="browse")
    for key,label,width in [("name","Путь",440),("type","Тип",100),("size","Байт",100)]:
        table.heading(key,text=label)
        table.column(key,width=width)
    scroll=ttk.Scrollbar(main,command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    info=Text(main,height=10,wrap="word",font=("Consolas",10))
    info.pack(side="bottom",fill="x",pady=6)
    scroll.pack(side="right",fill="y")
    table.pack(fill="both",expand=True)
    api=None
    folder=""
    rows={}
    def report(data):
        info.delete("1.0",END)
        info.insert(END,data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2))
    def display(entries,label):
        heading.config(text=TITLE+("    /    " if isinstance(api,Dropbox) else "    /    ДЕМО    /    ")+label)
        table.delete(*table.get_children())
        rows.clear()
        for row in entries:
            p=row["path_display"]
            rows[table.insert("","end",values=(p,row[".tag"],row.get("size","")))]=p
    def refresh():
        display(api.listing(folder),folder or "Корневая папка")
    def start_login():
        from threading import Thread
        from queue import Queue
        replies=Queue()
        def worker():
            try:replies.put(login())
            except Exception as e:replies.put(e)
        def finish():
            nonlocal api,folder
            if replies.empty():
                root.after(100,finish)
                return
            for button in bar.winfo_children():button.state(["!disabled"])
            try:
                client=replies.get()
                if isinstance(client,Exception):raise client
                if not client:return
                api=client
                folder=""
                refresh()
                report(api.profile())
            except Exception as e:report(str(e))
        for button in bar.winfo_children():button.state(["disabled"])
        report("Разрешите вход в браузере. Ожидание до четырёх минут.")
        Thread(target=worker,daemon=True).start()
        root.after(100,finish)
    def act(op):
        nonlocal api,folder
        try:
            if op=="Демо":
                from offline import Local
                api=Local(TITLE)
                folder=""
                refresh()
                report(api.profile())
                return
            if op=="Войти":
                return start_login()
            if api is None: raise ValueError("Сначала нажмите «Войти»")
            if op=="Профиль":return report(api.profile())
            if op=="Обновить":return refresh()
            if op=="Вверх":
                folder=folder.rpartition("/")[0]
                return refresh()
            if op=="Поиск":
                q=simpledialog.askstring(op,"Часть имени")
                if q:display(api.search(q),"Поиск по имени     "+q)
                return
            if op=="Все ссылки":return report(api.links())
            if op=="Новая папка":
                n=simpledialog.askstring(op,"Имя папки")
                if n:
                    api.call("files/create_folder_v2",{"path":folder+"/"+n})
                    refresh()
                return
            if op=="Загрузить":
                f=filedialog.askopenfilename()
                if f:
                    file=Path(f)
                    if file.stat().st_size>150000000:raise ValueError("Предел — 150 МБ")
                    dest=folder+"/"+file.name
                    exists=any(x["name"].casefold()==file.name.casefold() for x in api.listing(folder))
                    if exists and not messagebox.askyesno(op,"Заменить "+dest+"?"):return
                    report(api.upload(dest,file.read_bytes(),exists))
                    refresh()
                return
            if not table.selection():raise ValueError("Выберите файл или папку")
            p=rows[table.selection()[0]]
            kind=table.item(table.selection()[0],"values")[1]
            if op=="Открыть":
                if kind=="folder":
                    folder=p
                    return refresh()
                op="Свойства"
            if op=="Свойства":return report(api.call("files/get_metadata",{"path":p}))
            if op=="Скачать":
                if kind!="file":raise ValueError("Выберите файл")
                dst=filedialog.asksaveasfilename(initialfile=p.split("/")[-1])
                if dst:
                    blob=api.call("files/download",{"path":p})
                    Path(dst).write_bytes(blob)
                    report("Скачано байт — "+str(len(blob)))
                return
            if op=="Ссылка":
                if messagebox.askyesno(op,"Получить или создать ссылку на "+p+"?"):
                    report(api.share(p))
                return
            if op=="Удалить":
                if not messagebox.askyesno(op,"Удалить "+p+" вместе с содержимым?"):return
                api.call("files/delete_v2",{"path":p})
            else:
                dst=simpledialog.askstring(op,"Полный новый путь с именем, например /Архив/1.txt",initialvalue=p)
                if not dst or dst==p:return
                api.call("files/"+("copy_v2" if op=="Копировать" else "move_v2"),{"from_path":p,"to_path":dst})
            refresh()
        except Exception as e:messagebox.showerror("Dropbox",str(e))
    ops=["Войти","Демо","Профиль","Вверх","Обновить","Новая папка","Загрузить","Скачать","Копировать","Переместить","Свойства","Поиск","Ссылка","Все ссылки","Удалить"]
    for i,op in enumerate(ops):
        ttk.Button(bar,text=op,command=lambda x=op:act(x)).grid(row=i if SIDE else i//7,column=0 if SIDE else i%7,padx=2,pady=2,sticky="ew")
    table.bind("<Double-1>",lambda e:act("Открыть"))
    report("Войти → разрешить доступ в браузере → вернуться в программу.\nДвойной щелчок открывает папку или показывает свойства файла.")
    root.mainloop()

if __name__=="__main__":ui()
