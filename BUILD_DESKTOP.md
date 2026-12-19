# Build Desktop Windows — Presidente Tricolor v9.5 (Electron)

Este projeto usa **Electron + `electron-builder`** com o **Python 3.12.8 Embeddable (Windows x64) + Flask** embutidos via `pythonw.exe` (sem abrir terminal preto, sem precisar instalar Python no PC de destino e sem alterar regras ou telas do jogo).

> Nota: o projeto original é Flask + HTML/CSS/JS puro (sem Vite/React). A navegação já é feita por estado no cliente (`goScreen`) e os assets em `templates/index.html` e `dist/index.html` usam caminhos relativos (`./`).

## Executáveis gerados

- **Portátil (clicável direto):** `dist-electron\Presidente Tricolor 9.5.0 Portable.exe`
- **Instalador Windows (NSIS):** `dist-electron\Presidente Tricolor Setup 9.5.0.exe`

## Como gerar no Windows

1. Dê duplo clique em `gerar_exe.bat` **ou** execute no terminal:
   ```bash
   npm install
   npm run electron:build
   ```
2. Para rodar em modo desenvolvimento (web tradicional ou Electron):
   - Web (`localhost`): `npm run dev` (ou `jogar.bat`)
   - Electron dev: `npm run electron:dev`

## Atalho na Área de Trabalho

- Pelo **Instalador (`Setup`)**: o atalho na Área de Trabalho e no Menu Iniciar é criado automaticamente.
- Pelo **Portátil (`Portable`)**: clique com o botão direito no `.exe` → **Mostrar mais opções** → **Enviar para** → **Área de trabalho (criar atalho)**.

## Migração de saves (`localhost` → `.exe`)

1. No navegador (`localhost`), abra **Hub & Saves → 2. Jogos Salvos → Exportar JSON** para baixar seu backup.
2. No aplicativo `.exe`, abra **Hub & Saves → 2. Jogos Salvos → Importar JSON** e selecione o arquivo baixado.
