# Entrevozes P0
Extraia tudo em uma pasta nova, incluindo .github. Node 22 ou 24. Execute npm ci e npm run dev. Para conferir a versão estática execute npm run build e npm run preview. Use HTTP mesmo em desenvolvimento. Não abra index.html diretamente.
Docker local: docker compose up --build e http://localhost:8080.
GitHub Pages: envie o conteúdo desta pasta para a raiz do repositório. Em Settings → Pages selecione GitHub Actions e execute Entrevozes Pages na branch main. O workflow usa o caminho fornecido pelo Pages. Para simular use BASE_PATH=/entrevozes npm run build e sirva build/ no endereço /entrevozes/. Para raiz, refaça a compilação sem BASE_PATH.
As seis fotos estão em static/fotos. Se o Bolt omitir binários na importação, mantenha a cópia local como fonte e use npm ci e npm run dev nela. Protótipo com perfis locais simulados. Use dados fictícios. A publicação pode ser pública.
