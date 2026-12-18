"""Учебный режим. Данные живут в памяти до выхода, ссылки не публикуются."""
from pathlib import PurePosixPath
class Local:
    def __init__(self,title):
        self.items={"/Демо":None,"/Демо/Пример.txt":title.encode()}
        self.shared={}
    def meta(self,path):
        data=self.items[path]
        return {".tag":"folder" if data is None else "file","path_display":path,
                "name":path.split("/")[-1],"size":len(data or b"")}
    def listing(self,path):
        return [self.meta(p) for p in self.items if p.rpartition("/")[0]==path]
    def profile(self):
        return {"Режим":"Демо без сети","Байт в памяти":sum(len(b or b"") for b in self.items.values())}
    def search(self,query):
        return [self.meta(p) for p in self.items if query.lower() in p.split("/")[-1].lower()]
    def share(self,path):
        self.shared[path]="demo://local"+path
        return self.shared[path]+" (только демонстрация)"
    def links(self):return self.shared
    def upload(self,path,blob,overwrite=False):
        if not path.startswith("/") or str(PurePosixPath(path))!=path or ".." in path.split("/") or path=="/":
            raise ValueError("Укажите полный путь")
        parent=path.rpartition("/")[0]
        if parent and (parent not in self.items or self.items[parent] is not None):
            raise ValueError("Нет родительской папки")
        if path in self.items and (not overwrite or self.items[path] is None):
            raise ValueError("Имя занято")
        self.items[path]=blob
        return self.meta(path)
    def call(self,op,args):
        p=args.get("path",args.get("from_path"))
        if op=="files/get_metadata":return self.meta(p)
        if op=="files/download":return self.items[p]
        if op=="files/create_folder_v2":return self.upload(p,None)
        tree=[k for k in self.items if k==p or k.startswith(p+"/")]
        if "to_path" in args:
            dst=args["to_path"]
            if dst.startswith(p+"/"):raise ValueError("Нельзя поместить папку в себя")
            self.upload(dst,self.items[p])
            for k in tree:self.items[dst+k[len(p):]]=self.items[k]
        if op in ("files/move_v2","files/delete_v2"):
            for k in tree:
                del self.items[k]
                self.shared.pop(k,None)
