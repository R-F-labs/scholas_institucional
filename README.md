# Scholas

Abra index.html em qualquer navegador para revisar a página. A versão publicada é HTML, CSS e JavaScript estáticos e funciona sem Python.

Para editar, altere o catálogo em products.json, as seções em sections e os estilos e scripts em assets. Os metadados ficam em page.tpl. Execute python build.py para gerar index.html e scholas-web.zip.

Para publicar, extraia somente scholas-web.zip na raiz do site. O pacote inclui o HTML, arquivos de estilo, scripts, imagens, robots.txt e sitemap.xml.

Antes da publicação, valide o e-mail comercial e o domínio. Os padrões são contato@scholas-ai.com.br e https://scholas-ai.com.br/. A configuração existente do ScholasAI encaminha o domínio principal para a aplicação de idiomas. Planeje a troca de domínio e redirecionamentos antes de substituir o site.

Para refazer a imagem social, abra social.html no navegador com área de 1200 × 630 pixels, escala 1, e exporte a captura para assets/scholas.png. Execute o gerador de novo.

## Catálogo e imagens

Cada identificador de products.json tem uma entrada em details.json com o público, três exemplos de uso e as legendas. As legendas seguem a ordem das imagens 1.webp, 2.webp e 3.webp em `assets/products/<identificador>/`. A primeira imagem ocupa a largura do mosaico.

As imagens do Estadia e do ScholasAI vêm das capturas de teste e de demonstração dos projetos. As demais mostram páginas ou componentes renderizados localmente com dados de exemplo. Ao atualizar as telas, confira a presença de dados pessoais, credenciais, preços e informações internas antes de gerar o pacote.

## Verificação local

Execute `python build.py` e depois `python test_site.py` dentro desta pasta. Apenas os testes dependem do Playwright para Python e de um navegador Chromium. Para usar o Edge instalado, defina `$env:BROWSER_CHANNEL = "msedge"` no PowerShell antes de rodar os testes.

O teste abre o ZIP em uma pasta temporária e verifica os arquivos, as imagens, os destinos dos links, o layout em 15 dimensões, os filtros, o menu, a rolagem e a galeria com teclado e toque emulado.

## GitHub Pages

A cada push na branch `main`, o workflow `.github/workflows/pages.yml` gera e publica apenas o conteúdo de `scholas-web.zip`. O endereço recebido do Pages em `PAGES_BASE_URL` é usado no pacote para o link canônico, metadados sociais, dados estruturados, robots.txt e sitemap.xml. O build local sem essa variável mantém o domínio institucional original.

Endereço provisório [Scholas no GitHub Pages](https://r-f-labs.github.io/scholas_institucional/).
