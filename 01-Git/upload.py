"""Перенос полного комплекта в свой пустой репозиторий GitHub. Нужен настроенный SSH."""
from pathlib import Path
import re, subprocess, shutil, tempfile, hashlib
BASE=Path(__file__).resolve().parents[1]
def git(folder,*args):
    return subprocess.check_output(['git',*args],cwd=folder).decode('utf8','replace').strip()
def main():
    address=input("Пустой приватный репозиторий GitHub (LOGIN/REPO) — ").strip()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_-][A-Za-z0-9_.-]*',address):
        raise SystemExit("Ожидается LOGIN/REPO")
    remote="git@github.com:"+address+".git"
    if git(BASE,'ls-remote',remote):
        raise SystemExit("Репозиторий уже содержит данные. Ничего не отправлено.")
    listing=(BASE/'01-Git'/'manifest.txt').read_text(encoding="utf-8-sig").splitlines()
    with tempfile.TemporaryDirectory() as tmp:
        dst=Path(tmp)/'project'
        git(BASE,'clone','-q',BASE/'01-Git'/'project.bundle',dst)
        git(dst,'config','core.autocrlf','false')
        # Не отправляем новые пользовательские файлы, пароли и локальные настройки.
        for line in listing:
            digest,rel=line.split('  ',1)
            src=(BASE/rel).resolve()
            if not src.is_relative_to(BASE) or hashlib.sha256(src.read_bytes()).hexdigest()!=digest:
                raise SystemExit("Файл изменён. Используйте свежую распаковку — "+rel)
            target=dst/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,target)
        shutil.copyfile(BASE/'01-Git'/'manifest.txt',dst/'01-Git'/'manifest.txt')
        git(dst,'add','-f','.')
        git(dst,'-c','user.name=Student1','-c','user.email=student1@example.org','commit','-m','Клуб «Вертикаль». Лабораторные работы 1–7')
        print(git(dst,'show','--stat','--format=short','HEAD'))
        if input("Отправить файлы и историю Git в "+address+"? Введите YES — ")!='YES':
            return
        git(dst,'push','--atomic',remote,'master','--tags',*['refs/remotes/origin/'+b+':refs/heads/'+b for b in ('1','draft','patches')])
        assert git(dst,'rev-parse','HEAD') in git(dst,'ls-remote',remote,'refs/heads/master')
        print("Готово — https://github.com/"+address)
if __name__=="__main__": main()
