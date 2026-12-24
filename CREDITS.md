# Créditos / Credits

## Criação / Creator
- **Moguel0818**: criação, direção do projeto e testes / creator, project direction and testing

## Colaboradores / Contributors
*Ainda ninguém por aqui. Contribua e seu nome aparece nesta lista!*
*No one yet. Contribute and your name will appear here!*

<!-- Formato / Format:  - **Nome / Name** ([@usuario](https://github.com/usuario)): o que fez / what they did -->

## Desenvolvimento / Development
- Código escrito com auxílio de IA: **Claude** (Anthropic) / Code written with AI assistance: **Claude** (Anthropic)
- Faz parte da família do [EternalDub](https://github.com/EternalTools/EternalDub) (mesma busca do FFmpeg, mesmo
  tema escuro e o mesmo jeito de gerar o .exe) / Part of the EternalDub family

## Programas e bibliotecas usados / Third-party software
O EternalRemux usa estes projetos (não incluídos neste repositório) / EternalRemux relies on these projects (not
included in this repository):
- [FFmpeg](https://ffmpeg.org/): leitura e cópia dos fluxos de áudio/vídeo, montagem do MKV / stream reading,
  copying and MKV muxing
- [Qt for Python (PySide6)](https://www.qt.io/qt-for-python): interface gráfica / user interface
- [PyInstaller](https://pyinstaller.org/): só para gerar o programa independente / only to build the standalone
  program

A leitura das playlists (.mpls) e da ISO (UDF 2.50) foi escrita do zero a partir dos formatos públicos (ECMA-167,
OSTA UDF 2.50). Só para criar e conferir as amostras dos testes (nada disso vai junto com o programa) / Written from
scratch from the public formats; only used to build and check the test samples (not shipped):
- [tsMuxeR](https://github.com/justdan96/tsMuxer) (Apache-2.0): gerou as ISOs e playlists de teste
- [libbluray](https://www.videolan.org/developers/libbluray.html) (LGPL): referência do que um player entende de
  cada playlist (`tests/amostras/*.libbluray.json`)
