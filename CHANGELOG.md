# Histórico de versões

## 1.2 — 22/12/2026

**Português**

- **Interface em inglês.** O programa inteiro (janelas, avisos, registro e relatórios) agora existe em português e inglês. A escolha fica no canto de cima, à direita e vale para todas as ferramentas EternalTools; na primeira vez, segue o idioma do Windows. O EternalDub e o EternalSite continuam com a opção deles.

**English**

- **English interface.** The whole program (windows, messages, log and reports) is now available in Portuguese and English. The choice is at the top right and applies to all EternalTools; the first time, it follows the Windows language. EternalDub and EternalSite keep their own option.

## 1.1.3 — 22/11/2026

**Corrigido: com o FFmpeg em desenvolvimento (os pacotes "git", como o da gyan.dev de novembro de 2026), a
conferência reprovava todo MKV** — "DIFERENTES (None / None)" em todas as faixas, e o arquivo ficava com
`_NAO_CONFERIDO` no nome, mesmo perfeito. Essa versão do FFmpeg mudou o formato em que o `streamhash` (a soma MD5
de cada faixa, que a conferência compara) é escrito: agora vem um cabeçalho e as linhas não têm mais o "MD5=". A
1.1.2 só lia o formato antigo, então não achava nenhum MD5 e "None" não é igual a nada.
- **Interface com texto mínimo (22/12/2026):** rótulos de 1 ou 2 palavras; explicações, codecs e regras aparecem ao parar o mouse (e no leitor de tela). Nada mudou no funcionamento.
- A conferência lê os dois formatos (o do FFmpeg até o 9.0.x e o novo). Nada mais mudou na junção nem na conferência:
  um MKV que a 1.1.2 deixou `_NAO_CONFERIDO` com "None / None" em todas as faixas não tinha defeito nenhum, só não
  foi conferido (para ter a conferência, gere de novo com a 1.1.3).
- Se um dia o FFmpeg não devolver o MD5 de uma faixa, a conferência diz isso ("não deu para conferir: o FFmpeg não
  devolveu o MD5...") em vez de "DIFERENTES (None / None)".
- Os testes agora também rodam com o FFmpeg em desenvolvimento sem poder falhar calado: na 1.1.2 essa execução no
  GitHub podia falhar sem deixar a verificação vermelha, e foi assim que o problema passou.
- Testado com o FFmpeg 6.1, 9.0.2 e duas versões em desenvolvimento (14/11 e 22/11/2026): 54 testes, todos OK (com a
  1.1.2, 15 falhavam na versão em desenvolvimento).

## 1.1.2 — 07/11/2026

**Corrigido: no modo "Um MKV por capítulo", o programa ficava parado em "Procurando os quadros-chave..."** (mais de
uma hora, num `.m2ts` de 5 GB, com o FFmpeg 9). A causa é um defeito do próprio FFmpeg, do 8.0 ao 9.0.x: o protocolo
`subfile`, que o EternalRemux usa para ler o `.m2ts` de dentro da ISO sem montar, erra a conta quando pula para uma
posição de um trecho maior que 2 GB (usa um número de 32 bits). A 1.1.1 pedia ao FFmpeg para pular até cada marca
de capítulo; com a conta errada ele caía no lugar errado e ficava lendo gigabytes atrás do horário, sem mostrar nada.
- A ISO agora é lida em pedaços de até 1 GB, juntados pelo protocolo `concat` do FFmpeg (que faz as contas certas).
  Testado com o FFmpeg 9.0.2 numa ISO de 69 minutos e 4,25 GB como a das coletâneas: os pacotes lidos são idênticos
  aos do FFmpeg 6.1, byte a byte. O mesmo defeito podia fazer o FFmpeg 8/9 **perder os primeiros ~0,4 s** de um
  clipe de 2 a 4 GB também no modo por playlist, e a conferência não via (lia o disco do mesmo jeito errado).
- O `.m2ts` é lido **uma vez só**, do começo ao fim, e os quadros-chave de todos os capítulos saem dessa leitura
  (nada de pular até cada marca). Na ISO de teste: 11 s para os 4,25 GB, com a barra andando.
- **Nova conferência antes de começar cada clipe**: o 1º quadro de vídeo que o FFmpeg entrega (horário e posição)
  tem que ser o mesmo que o EternalRemux acha lendo o arquivo sozinho. Se o FFmpeg estiver lendo errado, para tudo
  com uma mensagem clara, antes de gravar qualquer coisa.
- Corrigido: com o **FFmpeg 9**, a conferência dos capítulos dava erro ("Invalid time base: -1"): o FFmpeg 9 tirou
  essa forma da opção `-enc_time_base`. Agora usa a forma nova (`demux`) a partir do FFmpeg 6.1.
- A barra anda em todas as etapas (antes ficava parada no fim durante a conferência), e o estado mostra o tempo
  decorrido, que anda a cada segundo: dá para ver que não travou.
- Se o FFmpeg ficar 15 minutos sem avançar, ele é parado e o erro aparece no registro (antes a janela esperava para
  sempre).
- O registro mostra cada capítulo achado (de onde até onde no `.m2ts`) e quantos arquivos vão sair de verdade (antes
  dizia "Gerando 9 arquivo(s)" contando as playlists, não os capítulos).
- Confere se há espaço livre antes de gerar os capítulos.
- Os testes também rodam com o FFmpeg 9 e com a versão em desenvolvimento do FFmpeg no GitHub (50 testes).

## 1.1.1 — 07/11/2026
- Corrigido: depois de abrir o disco, o botão **Gerar MKV** ficava desativado e clicar nele não fazia nada (os
  botões eram atualizados um instante antes de o disco aberto ser guardado). O teste da janela agora clica no
  botão de verdade.
- Botões desativados agora aparecem em cinza no tema escuro (antes ficavam iguais aos ativos).

## 1.1 — 07/11/2026
- **Um MKV por capítulo** (agora o padrão): cada capítulo — numa coletânea de videoclipes, cada clipe — vira um
  arquivo, cortado no quadro-chave sem recodificar. Nenhum quadro nem amostra de som se perdem; com GOP aberto, só o
  quadro-chave do capítulo seguinte se repete (1 quadro) no fim de cada um. Áudio PCM/FLAC cortado na amostra exata.
- Conferência dos capítulos independente do corte: o `.m2ts` inteiro do disco é decodificado e cada arquivo é
  comparado com o trecho dele, quadro a quadro.
- Capítulo que passa por mais de um clipe: montado como uma playlist pequena.
- Vídeo gravado duas vezes no disco (dois `.m2ts` idênticos, conferidos byte a byte) aparece como *igual à...*.
- A janela mostra quantos arquivos vão sair. As três formas de dividir explicadas na janela e no README.
- Linha de comando: `--capitulos`.

## 1.0 — 07/11/2026
Primeira versão.
- Blu-ray (ISO, pasta ou unidade) → MKV **sem recodificar**: vídeo (H.264, HEVC, MPEG-2), Dolby Digital,
  Dolby Digital Plus, Dolby TrueHD (com o núcleo AC-3 como faixa separada), DTS e legendas PGS passam byte a byte.
- LPCM → PCM com as mesmas amostras (o MKV não aceita o LPCM no formato do disco); FLAC opcional (sem perdas).
- **ISO lida direto, sem montar e sem extrair** (leitor UDF 2.50 próprio); se não der, monta a ISO (somente
  leitura) e desmonta no fim.
- Lê as playlists do disco: clipes na ordem, tempos exatos de cada um, capítulos, ângulos, idiomas e ordem das faixas
  como no menu do disco. Usa a cópia de BACKUP se uma playlist estiver estragada.
- Recomenda o que extrair: todo o conteúdo do disco sem repetir (o "assistir tudo" entra; as partes que já estão
  nele não). Avisa repetidas, curtas, ângulos e clipes que faltam.
- Tempos: cada clipe entra no ponto em que um player o tocaria; emendas perfeitas mantêm os horários do disco;
  trechos que começam no meio de um clipe são lidos a partir do byte do quadro-chave (sem começo quebrado).
- Conferência: o MKV é comparado com o disco fluxo a fluxo (vídeo e PCM decodificados quadro a quadro, o resto byte a
  byte). Só ganha o nome final se passar; senão fica `_NAO_CONFERIDO`.
- Confere o MD5 da ISO com o `.md5` ao lado dela antes de começar.
- Relatório `.txt` junto dos MKV (o que foi feito, faixas, conferência, versão do FFmpeg), para o acervo.
- Janela (PySide6, tema escuro do EternalDub) e linha de comando (`EternalRemux_core.py`).
