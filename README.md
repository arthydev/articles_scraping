# Articles Scraper

Scraper robusto, modular e assíncrono para extração de artigos.
Construído com Python, Playwright, asyncio e BeautifulSoup.

## Instalação

1. Criação do ambiente virtual:
```bash
python -m venv venv
venv\Scripts\activate  # No Windows
# ou no Linux/Mac: source venv/bin/activate
```

2. Instalação das dependências:
```bash
pip install -r requirements.txt
```

3. Instalação dos navegadores do Playwright:
```bash
playwright install chromium
```
## Como alterar a url inicial

Abra o arquivo `config.py` e altere a variável `START_URL` para a URL desejada.

## Como executar

Para iniciar o scraping, basta executar o script principal:
```bash
python main.py
```

## Estrutura do projeto

- `main.py`: Ponto de entrada que inicializa e exibe as estatísticas finais.
- `config.py`: Variáveis de configuração (concorrência, timeouts, diretórios).
- `crawler.py`: Orquestra a navegação assíncrona com Playwright.
- `extractor.py`: Extrai os dados específicos de cada artigo.
- `parser.py`: Limpa o HTML e extrai links/textos puros.
- `markdown_converter.py`: Converte o HTML limpo para Markdown preservando a formatação essencial.
- `models.py`: Validação de dados usando Pydantic.
- `storage.py`: Responsável por salvar os arquivos no disco de forma assíncrona e segura.
- `logger.py`: Configuração do Loguru para logs no console e em arquivo.
- `utils.py`: Funções auxiliares (slugificação, limpeza de URLs).

## Como alterar configurações

Abra o arquivo `config.py` para alterar:
- `MAX_CONCURRENT_PAGES`: Limite de páginas simultâneas.
- `DOWNLOAD_IMAGES`: Definir como `False` para pular o download.
- `HEADLESS`: Mostrar ou ocultar o navegador.
- `RETRY_COUNT`: Quantidade de tentativas antes de falhar um artigo.

## Como exportar resultados

Os resultados são salvos automaticamente no diretório `output/`:
- `output/articles_urls.json`: URLs encontradas.
- `output/articles.json`: Arquivo consolidado com todos os dados.
- `output/json/`: JSON de cada artigo separadamente.
- `output/html/`: HTML limpo de cada artigo.
- `output/markdown/`: Versão convertida em Markdown de cada artigo.
- `output/images/`: Imagens encontradas nos artigos.
