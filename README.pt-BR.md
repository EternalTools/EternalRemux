<p align="center"><img src="icone.png" width="128" alt="EternalRemux"></p>

# EternalRemux

🇺🇸 **[Read in English](README.md)**

**Blu-ray → MKV sem perder nada.** Abre a ISO (ou a pasta/unidade do disco), mostra as playlists, e monta um MKV com
o vídeo, os áudios, as legendas e os capítulos **exatamente como estão no disco**: nada é recodificado. No fim, ele
compara o MKV com o disco, faixa por faixa, e só dá o nome final ao arquivo se estiver tudo idêntico.

**⬇️ O jeito mais fácil:** baixe o **[EternalTools-Instalador.exe](https://github.com/EternalTools/EternalTools/releases/latest/download/EternalTools-Instalador.exe)**, abra e clique em **Instalar** no EternalRemux. Ele cuida do FFmpeg e das atualizações, e não precisa de Python. Se o Windows avisar, clique em **Mais informações ▸ Executar assim mesmo**. [Conheça o EternalTools](https://github.com/EternalTools/EternalTools).

<!-- imagens -->
<p align="center">
  <img src="docs/demo.gif" alt="O EternalRemux lê um Blu-ray e salva o filme em MKV sem perda" width="760">
</p>

<p align="center">
  <a href="docs/disco.png"><img src="docs/disco.png" alt="O que há no disco" title="O que há no disco" width="380"></a>
  <a href="docs/pronto.png"><img src="docs/pronto.png" alt="MKV pronto e conferido" title="MKV pronto e conferido" width="380"></a>
</p>

<sub>Nas imagens: <i>Viagem à Lua</i> (Georges Méliès, 1902), música brasileira gravada entre 1902 e 1914 (Internet Archive) e narrações do LibriVox, tudo em domínio público.</sub>
<!-- /imagens -->

Faz parte da família do [EternalDub](https://github.com/EternalTools/EternalDub) (e do EternalCut): o BDRemux que sai
daqui pode ir direto para eles.

**Idioma:** português ou inglês, no canto de cima, à direita. A escolha vale para todas as ferramentas EternalTools (o EternalDub e o EternalSite têm a opção deles).

---

## O que "sem perdas" quer dizer aqui

| No disco | No MKV | Muda alguma coisa? |
|---|---|---|
| Vídeo H.264, HEVC (4K/HDR), MPEG-2 | o mesmo fluxo | **Nada.** Cópia direta. |
| Dolby Digital, Dolby Digital Plus, Dolby TrueHD, DTS, DTS-HD | o mesmo fluxo | **Nada.** Cópia byte a byte. |
| Legendas PGS | o mesmo fluxo | **Nada.** |
| LPCM | PCM | **As mesmas amostras.** O MKV não aceita o LPCM no formato do Blu-ray, então só a ordem dos bytes de cada amostra muda (é como escrever o mesmo número de trás para frente). |
| LPCM (opção FLAC) | FLAC | **As mesmas amostras**, compactadas sem perdas (como um zip: o arquivo fica menor e o som que sai é idêntico). |
| Capítulos, idiomas, ordem das faixas | iguais | Lidos da playlist do disco. |

O Dolby TrueHD do Blu-ray vem com um "núcleo" AC-3 junto (para aparelhos antigos). O EternalRemux mantém os dois,
como faixas separadas (dá para desligar o núcleo nas opções).

### E extrair a ISO com o 7-Zip, perde qualidade?
Não. Extrair nunca comprime nem muda nada: os arquivos saem idênticos (e a compactação do zip/7z também é sem
perdas). Só que o 7-Zip normalmente **nem abre** ISO de Blu-ray: ela usa o sistema de arquivos UDF 2.50, e o 7-Zip
responde "Unsupported feature". Por isso o EternalRemux **lê a ISO direto**, sem montar e sem extrair (e sem gastar
espaço com uma cópia de 25 GB). Se algum disco não der para ler assim, ele monta a ISO no Windows (somente leitura) e
desmonta no fim.

---

## Como usar (sem programar)

### Instalar (uma vez só)
**Pelo EternalTools (o mais fácil):** baixe e abra o **[EternalTools-Instalador.exe](https://github.com/EternalTools/EternalTools/releases/latest/download/EternalTools-Instalador.exe)** e clique em **Instalar** no
EternalRemux. Não precisa de mais nada.

**Sem o EternalTools:** em **Releases**, baixe o `EternalRemux-Windows-pasta.zip`, extraia e abra o `EternalRemux.exe`.
Precisa do FFmpeg (item 2 abaixo).

**Pelo código:**
1. **Python 3**: baixe em [python.org](https://www.python.org/downloads/) e, na instalação, marque
   **"Add python.exe to PATH"**.
2. **FFmpeg**: abra o Prompt de Comando e rode `winget install Gyan.FFmpeg`
   (ou coloque `ffmpeg.exe` e `ffprobe.exe` na mesma pasta do EternalRemux).
3. Baixe os arquivos do EternalRemux (botão verde **Code ▸ Download ZIP**) e extraia numa pasta.

### Usar
1. Abra o EternalRemux pelo EternalTools ou, pelo código, com dois cliques em **`Iniciar_EternalRemux.bat`** (na
   primeira vez ele instala o PySide6 sozinho). Dica: arrastar a ISO para cima do `.bat` já abre o programa com ela.
2. **Abrir ISO...** (ou **Abrir pasta ou unidade...**, ou arraste a ISO para a janela).
3. Confira a tabela. As playlists **recomendadas já vêm marcadas**: é todo o conteúdo do disco sem repetir (o
   "assistir tudo" entra; as partes que já estão nele não entram de novo; extras com conteúdo próprio entram).
4. Se quiser, mude o nome do arquivo (duplo clique na coluna **Nome do arquivo**).
5. Escolha a pasta dos MKV e clique em **Gerar MKV**.

Se houver um arquivo `.md5` ao lado da ISO (como `PFVA BLU 1 REVA.md5`), o EternalRemux confere a ISO antes de
começar. Se o MD5 não bater, ele avisa: a ISO pode estar corrompida.

### A tabela
| Coluna | O que é |
|---|---|
| Playlist | o arquivo `.mpls` do disco (cada playlist é um "título": o filme, um extra, um clipe...) |
| Duração, Clipes, Capítulos, Tamanho | da playlist (clipes = arquivos `.m2ts` usados, em ordem) |
| Faixas | V = vídeo, A = áudios, L = legendas, com o idioma, na ordem do menu do disco |
| Observação | por que não está marcada: *igual à 00001*, *já está na 00000*, *curta (menu, aviso ou vinheta?)*, *falta o arquivo*, *2 ângulos*... |

### Opções
**Como dividir os arquivos** (o padrão é o primeiro):

| Opção | O que sai | Exemplo: coletânea de videoclipes com o bloco "1966–1967" (1:09:07, 18 capítulos) |
|---|---|---|
| **Um MKV por capítulo** | cada capítulo num arquivo | 18 arquivos, um por apresentação/clipe |
| Um MKV por playlist | o título inteiro, com os capítulos dentro | 1 arquivo de 1:09:07 com 18 capítulos |
| Um MKV por arquivo .m2ts | cada arquivo de vídeo do disco inteiro | 1 arquivo (o bloco todo está num .m2ts só) |

Uma "playlist" é um título do disco (o que o menu chama de filme, extra, bloco...). Ela usa um ou mais arquivos de
vídeo (`.m2ts`) e tem marcas de capítulo. Nas coletâneas, cada clipe costuma ser um **capítulo** dentro de um
`.m2ts` grande, por isso o padrão é cortar por capítulo. Playlists sem capítulos (ou com um só) saem num arquivo só.
O total que vai sair aparece embaixo da tabela ("vai gerar 73 arquivos").
- **LPCM → PCM** (padrão: as mesmas amostras) ou **LPCM → FLAC** (mesmas amostras, arquivo menor).
- **Conferir cada MKV com o disco no fim**: lê tudo de novo e compara (vídeo decodificado quadro a quadro; PCM/FLAC
  amostra a amostra; o resto byte a byte). Deixa o trabalho umas duas vezes mais demorado; vale a pena para o acervo.
- **Conferir o MD5 da ISO antes** (quando houver `.md5`).
- **Manter o núcleo AC-3** do Dolby TrueHD.
- **Ângulo**: em discos com vários ângulos de câmera.

### O que sai
- No modo **Um MKV por capítulo** (o padrão): `Nome do disco - 00000 - 01.mkv`, `Nome do disco - 00000 - 02.mkv`...
  (um por capítulo de cada playlist marcada). Nos outros modos: `Nome do disco - 00001.mkv` (um por playlist) ou um
  por `.m2ts`.
- `Nome do disco - EternalRemux.txt`: o relatório (data, versão do FFmpeg, MD5 da ISO, clipes, faixas, avisos e o
  resultado da conferência de cada arquivo). Bom para documentar o acervo.
- Se a conferência achar qualquer diferença, o arquivo fica como `..._NAO_CONFERIDO.mkv` e o relatório diz qual faixa
  não bateu.
- O MKV leva as etiquetas `ETERNALREMUX_FONTE` (ISO/disco), `ETERNALREMUX_ORIGEM` (playlist ou clipe) e
  `ETERNALREMUX_VERSAO`.

### Quanto demora
Nada é recodificado, então o tempo depende mais do disco (HD ou SSD) do que do processador. Para cada playlist:
1. **Lendo o .m2ts** (no modo por capítulo): o arquivo é lido uma vez, do começo ao fim, para achar os quadros-chave
   de todos os capítulos. Leva mais ou menos o tempo de copiar o arquivo.
2. **Montando**: lê o disco e grava os MKV (o tempo de uma cópia).
3. **Conferindo**: decodifica o vídeo do disco e o dos MKV e compara quadro a quadro. É a parte mais demorada.

Exemplo medido: uma ISO de 69 minutos e 4,25 GB (MPEG-2 480i + LPCM, 18 capítulos), num computador de 2 núcleos:
**5 min 22 s** no total (11 s lendo, 21 s montando os 18 capítulos, 4 min 50 s conferindo). Num HD comum, some
mais ou menos 1 minuto por leitura de 5 GB.

A barra mostra a etapa e a porcentagem, e o relógio ao lado anda a cada segundo. Se o FFmpeg ficar 15 minutos sem
avançar, o EternalRemux para ele e mostra o erro no registro, em vez de esperar para sempre.

---

## Como funciona (para quem quiser saber)

- **A ISO**: `EternalRemux_udf.py` lê o UDF 2.50 (âncora no setor 256 → volume lógico → partição de metadados →
  diretórios → arquivos). Cada `.m2ts` é um trecho contínuo de bytes dentro da ISO, e o FFmpeg o lê dali mesmo
  (protocolo `subfile`). Os bytes são os mesmos que o Windows mostraria montando a ISO (os testes conferem isso com uma
  ISO feita pelo tsMuxeR). Trechos maiores que 1 GB vão em pedaços, juntados pelo protocolo `concat`: o `subfile` do
  FFmpeg 8.0 a 9.0.x erra a conta ao pular dentro de um trecho de mais de 2 GB e lê do lugar errado sem avisar.
- **O FFmpeg está lendo certo?** Antes de cada clipe, o EternalRemux lê sozinho o começo do `.m2ts` e confere se o
  1º quadro de vídeo que o FFmpeg entrega é o mesmo (horário e posição em bytes). Se não for, para antes de gravar.
- **As playlists**: `EternalRemux_bd.py` lê cada `.mpls`: os clipes na ordem, os pontos de entrada e saída de cada um
  (em 45 kHz, a unidade do disco), as marcas de capítulo, os ângulos e a tabela de faixas (PID, formato e idioma, na
  ordem do menu). Conferido com a libbluray, a biblioteca usada pelos players de Blu-ray.
- **Os tempos**: cada clipe entra no MKV no ponto em que um player o tocaria. Quando o disco emenda os clipes sem
  interrupção (o relógio continua), os horários ficam iguais aos do disco. Quando cada clipe tem seu próprio relógio,
  ele é posto logo depois do anterior, com o vídeo e cada áudio na mesma distância que têm no disco (as faixas não se
  desalinham). Nada é cortado no meio: se o último quadro de áudio comprimido de um clipe passa alguns milissegundos do
  fim dele, ele fica inteiro.
- **Playlist que começa no meio de um clipe**: o clipe é lido a partir do byte exato do quadro-chave daquele ponto
  (como um player faz). Buscar por tempo no `.m2ts` cai depois do quadro-chave e estragaria o começo.
- **Achar os quadros-chave**: o `.m2ts` é lido uma vez, do começo ao fim, só os cabeçalhos dos pacotes (nada é
  decodificado), e o programa anota de cada pacote o horário, a posição em bytes e se é quadro-chave. Daí saem os
  pontos de corte de todos os capítulos de uma vez. (Até a 1.1.1 ele pedia ao FFmpeg para pular até cada marca; num
  `.m2ts` grande esse pulo pode demorar muito ou cair no lugar errado.)
- **Um MKV por capítulo**: cada capítulo começa no quadro-chave da marca de capítulo (o último antes dela, como um
  player pula de capítulo; o programa avisa quando a marca não cai em cima de um). O arquivo anterior termina ali.
  Nenhum quadro se perde. Com GOP aberto (o normal em MPEG-2 vindo de DVD), os 1–2 quadros que aparecem logo antes do
  quadro-chave dependem dele, então ficam no capítulo anterior junto com uma cópia do quadro-chave: é a única coisa
  repetida, 1 quadro no fim de cada capítulo. O som PCM/FLAC é cortado na amostra exata; o som comprimido e as
  legendas, no pacote (cada pacote vai para um arquivo só). A conferência não confia no corte: ela decodifica o
  `.m2ts` inteiro do disco e confere, capítulo por capítulo, que cada arquivo tem exatamente os quadros daquele
  trecho, na ordem, iguais.
- **Vídeo repetido em outro arquivo**: alguns discos gravam o mesmo vídeo duas vezes (por exemplo, um bônus que
  aparece em dois menus). Quando dois `.m2ts` têm o mesmo tamanho, o programa compara os dois byte a byte; se forem
  idênticos, a playlist aparece como *igual à...* em vez de ser recomendada de novo.
- **A montagem**: FFmpeg com cópia direta (`-c copy`), só o LPCM vira PCM/FLAC. Faixas, idiomas, títulos
  ("Dolby TrueHD 5.1", "LPCM 2.0 24 bits"...) e capítulos vêm do disco. O primeiro áudio é o padrão; nenhuma legenda
  é padrão.

### Linha de comando
```
python EternalRemux_core.py "D:\PF\PFVA BLU 1 REVA.iso" --listar
python EternalRemux_core.py "D:\PF\PFVA BLU 1 REVA.iso" --saida "D:\Remux"
python EternalRemux_core.py "E:\" --playlists 00001,00003 --flac --sem-conferir
```
Outras opções: `--capitulos` (um MKV por capítulo), `--clipes` (um por .m2ts), `--sem-md5`, `--sem-nucleo-ac3`,
`--todas-as-faixas`, `--angulo 2`, `--minimo 30`. Sem `--capitulos` nem `--clipes`, a linha de comando faz um MKV
por playlist.

---

## Limitações
- **Discos protegidos**: a ISO precisa estar sem a proteção AACS/BD+ (as ISOs de backup normalmente já estão). Com o
  vídeo criptografado, nenhum programa consegue ler, e o EternalRemux avisa.
- **3D**: sai em 2D (a segunda vista fica de fora). **Dolby Vision em duas camadas** (UHD): sai a camada principal
  (HDR10); a camada extra fica de fora, com aviso.
- **Legendas de texto do Blu-ray** (raríssimas) e **menus** não vão para o MKV.
- **Discos com centenas de playlists falsas** (proteção de alguns estúdios): o EternalRemux mostra todas e recomenda a
  mais longa sem repetir, mas pode não ser a certa; confira a duração do filme.

## Como foi testado
No ambiente do Claude (Linux, FFmpeg 6.1, 9.0.2 e a versão em desenvolvimento de novembro de 2026), 54 testes
automáticos (`python -m unittest discover -s tests -t .`):
- playlists e ISOs feitas pelo **tsMuxeR**, conferidas com o que a **libbluray** entende delas (tempos, clipes,
  capítulos, faixas, idiomas);
- ISO UDF 2.50 lida direto: os `.m2ts` tirados da ISO são idênticos byte a byte aos que o tsMuxeR grava numa pasta;
- H.264 (também entrelaçado), HEVC 10 bits, MPEG-2; LPCM 16/24 bits estéreo e 5.1 (PCM e FLAC), Dolby Digital,
  Dolby Digital Plus, Dolby TrueHD com núcleo AC-3, DTS, PGS; capítulos; ângulos; faixas em ordem diferente entre
  clipes; playlists que começam e terminam no meio de um clipe;
- sincronia medida de fora (um quadro branco e um bipe a cada segundo): imagem e som juntos (≤ 1 ms, a precisão do
  MKV), inclusive depois das emendas;
- **um MKV por capítulo**: MPEG-2 com GOP aberto e H.264 com GOP fechado, marcas em cima e fora do quadro-chave,
  capítulo que atravessa dois clipes, e uma ISO do tsMuxeR em MPEG-2 480i + LPCM (o formato das coletâneas de
  videoclipes): todo capítulo começa num quadro inteiro, a soma dos quadros e das amostras de som dos capítulos é
  exatamente a do disco (só o quadro-chave repetido do GOP aberto a mais) e imagem e som ficam juntos em cada
  arquivo;
- uma ISO de **69 minutos e 4,25 GB** como a das coletâneas (MPEG-2 480i + LPCM, 18 capítulos fora dos
  quadros-chave), com o FFmpeg 9.0.2: os 18 MKV saíram e conferiram em 5 min 22 s; a soma das amostras de som dos
  capítulos é exatamente a do disco (199.056.000) e a dos quadros, a do disco mais as 17 cópias de quadro-chave dos
  cortes; cada capítulo começa num quadro inteiro;
- o defeito do `subfile` do FFmpeg 8/9 reproduzido nessa ISO: num trecho só, o FFmpeg 9 perde o começo do clipe e as
  buscas por horário falham; em pedaços, os pacotes lidos são idênticos aos do FFmpeg 6.1; a conferência do 1º byte
  pega a leitura errada; e o resultado com pedaços de 64 KB é idêntico ao de um trecho só;
- o vigia: um FFmpeg mudo, ou com o progresso parado, é interrompido; a barra nunca volta; o `.m2ts` é lido uma vez
  só por playlist;
- a conferência reclama quando o MKV não é o da playlist (e quando os arquivos de capítulo são trocados), e lê o
  MD5 do FFmpeg nos dois formatos (o do 9.0.x e o da versão em desenvolvimento, que mudou; 1.1.3);
- vídeo gravado duas vezes no disco é reconhecido; um arquivo do mesmo tamanho com 1 byte diferente, não;
- a janela, sem tela: abrir o disco, marcar, renomear e gerar.

**Ainda não testado** (precisa do Windows e de discos de verdade): o `.exe`, a montagem da ISO pelo Windows (plano B),
VC-1, DTS-HD MA e Dolby Atmos de verdade (a conferência compara os bytes, mas não houve amostra), discos comerciais
grandes. Os testes também rodam no Windows e com o FFmpeg mais novo pelo GitHub (aba **Actions**).

## Licença
MIT. Veja [LICENSE](LICENSE) e [CREDITS.md](CREDITS.md).
