# Cópia local do site

Na pasta deste projeto, execute:

```bash
python3 servir.py
```

Abra [a prévia local](http://127.0.0.1:8765/). Se precisar usar outra porta, passe `--porta 8766`.

## Onde editar

- `index.html` contém a página inicial.
- Cada rota tem seu próprio `index.html`. Por exemplo, `services/growth-strategy/index.html` contém a página de Cibersegurança.
- `es/` contém as páginas da versão em espanhol.
- `assets/styles/` contém o CSS extraído de cada página. Procure os seletores das classes no HTML correspondente.
- `assets/framerusercontent.com/` contém imagens, fontes e JavaScript gerado pelo Framer. Algumas seções e interações são renderizadas por esse JavaScript.

A cópia veio da versão pública do site. As edições ficam nesta pasta e não sincronizam com o projeto no Framer. O envio dos formulários depende do serviço publicado e não foi testado.

## Página inicial da RINder

O menu aponta para seções do `index.html`. Os botões comerciais levam ao formulário da home. O logo, as quatro fotos e os ajustes da página inicial estão em `assets/rinder/`.

Fotos dos cards publicadas no Pexels:

- Infraestrutura resiliente — [Brett Sayles](https://www.pexels.com/photo/server-racks-on-data-center-5480781/)
- Servidores inteligentes — [ThisIsEngineering](https://www.pexels.com/photo/graph-on-laptop-screen-3861957/)
- Detecção de ameaças — [Tima Miroshnichenko](https://www.pexels.com/photo/close-up-view-of-system-hacking-in-a-monitor-5380664/)
- Inteligência embarcada — [Craig Dennis](https://www.pexels.com/photo/green-and-grey-circuit-board-57007/)

## SEO da home

A home tem título e descrição para busca, metadados de compartilhamento e dados estruturados de organização. As páginas legadas do Framer ficaram no projeto com `noindex`.

Ao publicar a home, use o endereço público final para a URL canônica, os metadados de URL e imagem de compartilhamento e, se houver um sitemap, as URLs dele. A vistoria e a solicitação de indexação no [Google Search Console](https://search.google.com/search-console/) dependem da versão pública e do acesso à propriedade.

## Contato comercial

O WhatsApp fica no balão flutuante de suporte. O formulário comercial usa o servidor `servir.py`, que salva as solicitações em `~/.local/share/rinder-security/contatos.sqlite3`, fora da pasta pública. Para consultar os contatos recebidos, execute `python3 servir.py --listar-contatos`.

Em uma hospedagem estática, o formulário precisa ser conectado a um endpoint de recebimento. A prévia local grava as solicitações, sem disparar e-mails.
# Rindersec
