# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""EternalRemux_en.py - interface em inglês: {texto em português: texto em inglês}.

A chave é o modelo exato passado a _t() no código, com os mesmos campos (%s, %d, {nome}...). Para melhorar uma
tradução, mude só o segundo texto. tests/test_idioma.py (ou rodar este arquivo) confere campos e sobras.
"""

EN = {
    "MPEG áudio":
        "MPEG audio",
    "texto":
        "text",
    "multicanal":
        "multichannel",
    "tipo 0x%02X":
        "type 0x%02X",
    "%s: arquivo cortado ou corrompido (posição %d, tamanho %d)":
        "%s: file cut off or corrupted (position %d, size %d)",
    "%s: não é uma playlist de Blu-ray (MPLS)":
        "%s: not a Blu-ray playlist (MPLS)",
    "%s: endereço da lista inválido":
        "%s: invalid list address",
    "%s: item %d com fim antes do começo":
        "%s: item %d ends before it starts",
    "Não achei a pasta BDMV em %s":
        "BDMV folder not found in %s",
    "%s estava com problema; usei a cópia de BACKUP (%s)":
        "%s had a problem; used the BACKUP copy (%s)",
    "vazia":
        "empty",
    "igual à %s":
        "same as %s",
    " (o mesmo vídeo gravado em outro arquivo: %s)":
        " (the same video stored in another file: %s)",
    "falta o arquivo %s.m2ts":
        "missing file %s.m2ts",
    "curta (menu, aviso ou vinheta?)":
        "short (menu, notice or ident?)",
    "já está na %s":
        "already in %s",
    "conteúdo repetido":
        "repeated content",
    "%d ângulos":
        "%d angles",
    "Arquivo não encontrado: %s":
        "File not found: %s",
    "Não consegui abrir a ISO %s.\n%s\nDica: monte a ISO com dois cliques e abra a unidade que aparecer.":
        "Could not open the ISO %s.\n%s\nTip: mount the ISO with a double-click and open the drive that appears.",
    "Mount-DiskImage falhou":
        "Mount-DiskImage failed",
    "ISO montada em %s (somente leitura)%s":
        "ISO mounted at %s (read-only)%s",
    " — já estava montada":
        " — it was already mounted",
    "a ISO montou, mas não tem pasta BDMV (%s)":
        "the ISO mounted, but has no BDMV folder (%s)",
    "hdiutil falhou":
        "hdiutil failed",
    "ISO montada em %s":
        "ISO mounted at %s",
    "a ISO montou, mas não tem pasta BDMV":
        "the ISO mounted, but has no BDMV folder",
    "udisksctl não encontrado":
        "udisksctl not found",
    "udisksctl loop-setup falhou":
        "udisksctl loop-setup failed",
    "não consegui montar %s":
        "could not mount %s",
    "ISO lida direto, sem montar (%s)":
        "ISO read directly, without mounting (%s)",
    "%d vídeo(s) gravados em pedaços na ISO (ex.: %s)":
        "%d video(s) stored in pieces in the ISO (e.g. %s)",
    "Não deu para ler a ISO direto (%s); montando...":
        "Could not read the ISO directly (%s); mounting it...",
    "Não encontrei %s":
        "Could not find %s",
    "Não achei um Blu-ray (pasta BDMV com PLAYLIST) em %s":
        "No Blu-ray (BDMV folder with PLAYLIST) found in %s",
    "EternalRemux_bd.py (versão %s) e EternalRemux_core.py (versão %s) não combinam.\nArquivo encontrado: %s":
        "EternalRemux_bd.py (version %s) and EternalRemux_core.py (version %s) do not match.\nFile found: %s",
    "FFmpeg não encontrado. Coloque ffmpeg.exe e ffprobe.exe ao lado do programa, ou rode no Prompt de "
    "Comando:  winget install Gyan.FFmpeg":
        "FFmpeg not found. Put ffmpeg.exe and ffprobe.exe next to the program, or run in a Command Prompt:  "
        "winget install Gyan.FFmpeg",
    "Este FFmpeg é antigo (%s). O EternalRemux precisa da versão 5 ou mais nova.":
        "This FFmpeg is old (%s). EternalRemux needs version 5 or newer.",
    "O %s ficou %d minutos sem avançar e foi parado.\nComando: %s\n%s":
        "%s went %d minutes without progress and was stopped.\nCommand: %s\n%s",
    "O %s terminou com erro (código %s):\n%s":
        "%s ended with an error (code %s):\n%s",
    "O ffprobe ficou 10 minutos sem terminar de ler as faixas de %s":
        "ffprobe spent 10 minutes without finishing reading the tracks of %s",
    "O ffprobe não conseguiu ler %s:\n%s":
        "ffprobe could not read %s:\n%s",
    "O ffprobe ficou 5 minutos sem conseguir ler o começo de %s":
        "ffprobe spent 5 minutes without managing to read the start of %s",
    "O FFmpeg não está lendo o clipe desde o começo: o 1º quadro de vídeo que ele entrega %s, mas no arquivo "
    "o 1º está no byte %d (horário %.3f s). Nada foi gravado. Isso é defeito desta versão do FFmpeg (%s): "
    "tente outra versão.\n(%s)":
        "FFmpeg is not reading the clip from the start: the 1st video frame it delivers %s, but in the file the "
        "1st one is at byte %d (time %.3f s). Nothing was written. This is a defect in this FFmpeg version (%s): "
        "try another version.\n(%s)",
    "está no byte %d (horário %.3f s)":
        "is at byte %d (time %.3f s)",
    "não veio":
        "did not come",
    "vídeo":
        "video",
    "áudio":
        "audio",
    "legenda":
        "subtitles",
    "%d canais":
        "%d channels",
    " (núcleo do TrueHD)":
        " (TrueHD core)",
    " (áudio secundário)":
        " (secondary audio)",
    "LPCM de %d bits ficou em PCM (o FLAC guardaria em outro tamanho de amostra)":
        "%d-bit LPCM was kept as PCM (FLAC would store it with a different sample size)",
    "fora da playlist":
        "not in the playlist",
    "A playlist %s usa %s.m2ts, que não está no disco.":
        "Playlist %s uses %s.m2ts, which is not on the disc.",
    "a playlist lista %s (PID 0x%04X), mas o .m2ts não tem essa faixa":
        "the playlist lists %s (PID 0x%04X), but the .m2ts does not have that track",
    "camada extra do Dolby Vision (PID 0x1015) ficou de fora: o MKV leva a camada principal (HDR10)":
        "Dolby Vision extra layer (PID 0x1015) was left out: the MKV carries the main layer (HDR10)",
    "segunda vista do 3D (PID 0x1012) ficou de fora: o MKV sai em 2D":
        "second 3D view (PID 0x1012) was left out: the MKV is 2D",
    "faixa %s PID 0x%04X não está na playlist: ficou de fora":
        "track %s PID 0x%04X is not in the playlist: left out",
    "o clipe":
        "the clip",
    "Lendo %s do começo ao fim para achar os quadros-chave (uma vez só%s)...":
        "Reading %s from start to end to find the keyframes (only once%s)...",
    "O ffprobe não achou nenhum pacote em %s":
        "ffprobe found no packets in %s",
    "   %s: %d pacotes lidos em %.0f s":
        "   %s: %d packets read in %.0f s",
    "   aviso: %d linha(s) da leitura de %s não deu para entender":
        "   note: %d line(s) from reading %s could not be understood",
    "O relógio de %s recomeça no meio do arquivo (faixa %d: de %.3f s volta para %.3f s, no byte %d). Não dá "
    "para cortar este clipe por horário com segurança. Use o modo \"Um MKV por clipe\" para ele.":
        "The clock of %s restarts in the middle of the file (track %d: from %.3f s back to %.3f s, at byte %d). "
        "This clip cannot be cut by time safely. Use the \"One MKV per clip\" mode for it.",
    "%s.m2ts: a playlist começa %.1f s depois do início do clipe (lido a partir do quadro-chave desse ponto)":
        "%s.m2ts: the playlist starts %.1f s after the start of the clip (read from that point's keyframe)",
    "%s.m2ts: a playlist começa no meio do clipe e não achei o quadro-chave; cortado por tempo":
        "%s.m2ts: the playlist starts in the middle of the clip and no keyframe was found; cut by time",
    "%s.m2ts: a playlist termina no meio do clipe; cortado no ponto OUT":
        "%s.m2ts: the playlist ends in the middle of the clip; cut at the OUT point",
    "%s.m2ts: a playlist termina antes do fim do clipe (cortado %.3f s depois do ponto OUT, para não perder "
    "áudio)":
        "%s.m2ts: the playlist ends before the end of the clip (cut %.3f s after the OUT point, so no audio is "
        "lost)",
    "playlist com %d ângulos: usando o ângulo %d":
        "playlist with %d angles: using angle %d",
    "%s.m2ts não está no disco.":
        "%s.m2ts is not on the disc.",
    "%s - clipe %s":
        "%s - clip %s",
    "Lendo as faixas de %s.m2ts...":
        "Reading the tracks of %s.m2ts...",
    "Nenhuma faixa de vídeo, áudio ou legenda que dê para ler em %s.m2ts. Se a ISO foi copiada de um disco "
    "comprado sem tirar a proteção (AACS), os vídeos estão criptografados e nenhum programa consegue ler "
    "assim.":
        "No readable video, audio or subtitle track in %s.m2ts. If the ISO was copied from a purchased disc "
        "without removing the protection (AACS), the videos are encrypted and no program can read them that way.",
    "Os clipes desta playlist têm as faixas em ordens diferentes e há faixas que dividem o mesmo PID (TrueHD "
    "com núcleo AC-3). Use o modo \"um MKV por clipe\" ou desligue o núcleo AC-3.":
        "The clips of this playlist have their tracks in different orders and some tracks share the same PID "
        "(TrueHD with AC-3 core). Use the \"one MKV per clip\" mode or turn off the AC-3 core.",
    "%s.m2ts não tem a faixa PID 0x%04X que os outros clipes têm. Use o modo \"um MKV por clipe\".":
        "%s.m2ts does not have the track PID 0x%04X that the other clips have. Use the \"one MKV per clip\" mode.",
    "os clipes têm as faixas em ordens diferentes: casando pelo PID":
        "the clips have their tracks in different orders: matching by PID",
    "lendo %s.m2ts":
        "reading %s.m2ts",
    "os cortes no meio de clipes deixaram %.3f s a mais no total (nada do disco foi perdido)":
        "the cuts in the middle of clips left %.3f s extra in total (nothing from the disc was lost)",
    "Tempo inválido no item %d (%s.m2ts) da playlist":
        "Invalid time in item %d (%s.m2ts) of the playlist",
    "Capítulo %02d":
        "Chapter %02d",
    "Pouco espaço em %s: precisa de uns %.1f GB, tem %.1f GB livres.":
        "Little space on %s: it needs about %.1f GB, %.1f GB are free.",
    "Montando %s (%s, %s)...":
        "Building %s (%s, %s)...",
    "não consegui ler o MKV: %s":
        "could not read the MKV: %s",
    "o MKV tem %d faixas, eram %d":
        "the MKV has %d tracks, there should be %d",
    "faixa %s saiu como %s":
        "track %s came out as %s",
    "duração %.3f s, a playlist tem %.3f s":
        "duration %.3f s, the playlist has %.3f s",
    "o vídeo do disco não começa num quadro-chave: os primeiros quadros podem aparecer quebrados no player "
    "(estão assim no disco)":
        "the disc's video does not start at a keyframe: the first frames may look broken in the player (they are "
        "like that on the disc)",
    "não deu para conferir: o FFmpeg não devolveu o MD5 %s (veja a versão do FFmpeg no registro)":
        "could not verify: FFmpeg did not return the MD5 %s (see the FFmpeg version in the log)",
    "de nenhum dos dois lados":
        "from either side",
    "do disco":
        "of the disc",
    "do MKV":
        "of the MKV",
    "Conferindo: lendo o disco de novo (vídeo decodificado quadro a quadro)...":
        "Verifying: reading the disc again (video decoded frame by frame)...",
    "Conferindo: lendo o MKV...":
        "Verifying: reading the MKV...",
    "quadros":
        "frames",
    "amostras":
        "samples",
    "idênticos":
        "identical",
    "DIFERENTES (%s / %s)":
        "DIFFERENT (%s / %s)",
    "Nenhuma faixa de vídeo, áudio ou legenda que dê para ler. Se a ISO foi copiada de um disco comprado sem "
    "tirar a proteção (AACS), os vídeos estão criptografados.":
        "No readable video, audio or subtitle track. If the ISO was copied from a purchased disc without "
        "removing the protection (AACS), the videos are encrypted.",
    "Playlist %s: %d capítulos. Procurando os quadros-chave...":
        "Playlist %s: %d chapters. Looking for the keyframes...",
    "Não achei o quadro-chave do capítulo em %.3f s de %s.m2ts":
        "Could not find the chapter keyframe at %.3f s of %s.m2ts",
    "%s.mpls, capítulo %d de %d":
        "%s.mpls, chapter %d of %d",
    "%s a %s":
        "%s to %s",
    "este capítulo passa por %d clipes: montado como uma playlist":
        "this chapter spans %d clips: built like a playlist",
    "o capítulo %d é mais curto que o espaço entre dois quadros-chave: ficou junto do capítulo seguinte":
        "chapter %d is shorter than the gap between two keyframes: it was joined with the next chapter",
    "capítulo %d: a marca está em %.3f s do clipe e o quadro-chave dela em %.3f s (o capítulo começa no "
    "quadro-chave, como no player)":
        "chapter %d: the mark is at %.3f s of the clip and its keyframe at %.3f s (the chapter starts at the "
        "keyframe, as in the player)",
    "   capítulo %0*d: %s, de %s a %s do %s.m2ts":
        "   chapter %0*d: %s, from %s to %s of %s.m2ts",
    "%d %s idênticos":
        "%d %s identical",
    "DIFERENTES: o disco tem %d %s nesse trecho, o MKV %d; o 1º diferente é o nº %d":
        "DIFFERENT: the disc has %d %s in this stretch, the MKV %d; the 1st different one is no. %d",
    " + 1 cópia do quadro-chave do capítulo seguinte (GOP aberto)":
        " + 1 copy of the next chapter's keyframe (open GOP)",
    "DIFERENTES: o MKV tem %d %s a mais depois do fim do trecho":
        "DIFFERENT: the MKV has %d extra %s after the end of the stretch",
    "Conferindo: decodificando o clipe %s.m2ts inteiro (quadro a quadro)...":
        "Verifying: decoding the whole clip %s.m2ts (frame by frame)...",
    "Conferindo os %d capítulos...":
        "Verifying the %d chapters...",
    "pacotes":
        "packets",
    "amostras: %s":
        "samples: %s",
    "idênticas":
        "identical",
    "Arquivo: %s":
        "File: %s",
    "Origem: %s — na playlist de %s; %s.m2ts de %s a %s":
        "Origin: %s — in the playlist at %s; %s.m2ts from %s to %s",
    "Origem: %s (%s, %d clipe%s: %s)":
        "Origin: %s (%s, %d clip%s: %s)",
    "Capítulos: %d":
        "Chapters: %d",
    "  [padrão]":
        "  [default]",
    "  aviso: ":
        "  note: ",
    "Origem: %s":
        "Origin: %s",
    "   PROBLEMA: ":
        "   PROBLEM: ",
    "Pronto: %s":
        "Done: %s",
    "Terminou com problemas: %s":
        "Finished with problems: %s",
    "  PROBLEMA: ":
        "  PROBLEM: ",
    "  conferência: %s — %s — %s":
        "  verification: %s — %s — %s",
    "  conferência desligada":
        "  verification off",
    "  Resultado: %s":
        "  Result: %s",
    "   aviso: ":
        "   note: ",
    "montando":
        "building",
    "conferindo":
        "verifying",
    "Cancelado durante a conferência: %s ficou com _NAO_CONFERIDO no nome.":
        "Canceled during verification: %s was left with _NAO_CONFERIDO (not verified) in its name.",
    "Pouco espaço em %s: os %d capítulos precisam de uns %.1f GB, tem %.1f GB livres.":
        "Little space on %s: the %d chapters need about %.1f GB, %.1f GB are free.",
    "Parou no meio: %d capítulo(s) já montados ficaram com _NAO_CONFERIDO no nome.":
        "Stopped midway: %d chapter(s) already built were left with _NAO_CONFERIDO (not verified) in their names.",
    "lendo o disco":
        "reading the disc",
    "%s: %d capítulos → %d arquivos":
        "%s: %d chapters → %d files",
    "ERRO em %s: %s":
        "ERROR in %s: %s",
    "  ERRO: %s":
        "  ERROR: %s",
    "pronto":
        "done",
    "%s %s  %s  %2d clipe(s)  %2d cap.  %s%s":
        "%s %s  %s  %2d clip(s)  %2d ch.  %s%s",
    "Blu-ray (ISO ou pasta) -> MKV sem perdas":
        "Blu-ray (ISO or folder) -> lossless MKV",
    "arquivo .iso, pasta do disco ou unidade (ex.: E:\\)":
        ".iso file, disc folder or drive (e.g. E:\\)",
    "só mostra as playlists":
        "only shows the playlists",
    "pasta dos MKV (padrão: ao lado da ISO)":
        "MKV folder (default: next to the ISO)",
    "ex.: 00001,00003 (padrão: as recomendadas *)":
        "e.g. 00001,00003 (default: the recommended ones *)",
    "um MKV por capítulo (cada videoclipe separado)":
        "one MKV per chapter (each music video separate)",
    "um MKV por .m2ts em vez de por playlist":
        "one MKV per .m2ts instead of per playlist",
    "LPCM -> FLAC (sem perdas, menor)":
        "LPCM -> FLAC (lossless, smaller)",
    "não compara disco x MKV no fim":
        "do not compare disc x MKV at the end",
    "não confere o MD5 da ISO":
        "do not check the ISO's MD5",
    "tira o núcleo AC-3 que vem com o TrueHD":
        "removes the AC-3 core that comes with TrueHD",
    "também as faixas do .m2ts que a playlist não lista":
        "also the .m2ts tracks the playlist does not list",
    "ângulo, em playlists com vários (padrão 1)":
        "angle, in playlists with several (default 1)",
    "segundos para uma playlist não ser 'curta'":
        "seconds for a playlist not to be 'short'",
    "Conferindo o MD5 da ISO com %s...":
        "Checking the ISO's MD5 against %s...",
    "MD5 DIFERENTE: a ISO está corrompida ou não é a mesma do .md5.\n  esperado %s\n  calculado %s\nUse "
    "--sem-md5 para seguir mesmo assim.":
        "DIFFERENT MD5: the ISO is corrupted or is not the one in the .md5.\n  expected %s\n  computed %s\nUse "
        "--sem-md5 to continue anyway.",
    "MD5 confere: %s":
        "MD5 matches: %s",
    "MD5 da ISO: confere com %s (%s)":
        "ISO MD5: matches %s (%s)",
    "Disco: %s%s":
        "Disc: %s%s",
    "Playlist %s não existe neste disco.":
        "Playlist %s does not exist on this disc.",
    "Relatório: %s":
        "Report: %s",
    "Falta o PySide6:   python -m pip install PySide6":
        "PySide6 is missing:   python -m pip install PySide6",
    "%s (versão %s) / EternalRemux_gui.py (%s): %s":
        "%s (version %s) / EternalRemux_gui.py (%s): %s",
    "Registro":
        "Log",
    "Abrir ISO…":
        "Open ISO…",
    "Abrir pasta…":
        "Open folder…",
    "Abrir pasta ou unidade...":
        "Open folder or drive...",
    "Sem disco":
        "No disc",
    "Abra uma ISO de Blu-ray (ou arraste para esta janela).":
        "Open a Blu-ray ISO (or drag it onto this window).",
    "Duração":
        "Duration",
    "Clipes":
        "Clips",
    "Cap.":
        "Ch.",
    "Tamanho":
        "Size",
    "Faixas":
        "Tracks",
    "Nome":
        "Name",
    "Nota":
        "Note",
    "★ Recomendadas":
        "★ Recommended",
    "Marcar as recomendadas":
        "Tick the recommended ones",
    "Todas":
        "All",
    "Marcar todas":
        "Tick all",
    "Nenhuma":
        "None",
    "Desmarcar todas":
        "Untick all",
    "Opções":
        "Options",
    "Por capítulo":
        "Per chapter",
    "Um MKV por capítulo (cada videoclipe/música num arquivo)":
        "One MKV per chapter (each music video/song in its own file)",
    "Cada capítulo da playlist vira um MKV, cortado no quadro-chave do capítulo, sem recodificar.\nNenhum "
    "quadro e nenhuma amostra de som se perdem: o que um capítulo não tem, o vizinho tem.\nPlaylists sem "
    "capítulos (ou com um só) saem num arquivo só.":
        "Each playlist chapter becomes an MKV, cut at the chapter's keyframe, without re-encoding.\nNo frame and "
        "no sound sample is lost: what one chapter lacks, its neighbor has.\nPlaylists without chapters (or with "
        "only one) go into a single file.",
    "Por playlist":
        "Per playlist",
    "Um MKV por playlist (o título inteiro, com os capítulos dentro)":
        "One MKV per playlist (the whole title, with the chapters inside)",
    "Por .m2ts":
        "Per .m2ts",
    "Um MKV por arquivo .m2ts (como está gravado no disco)":
        "One MKV per .m2ts file (as stored on the disc)",
    "Cada arquivo de vídeo do disco (BDMV/STREAM/*.m2ts) inteiro, sem capítulos.\nNum disco em que cada .m2ts "
    "é um bloco com vários clipes, sai o bloco inteiro.":
        "Each video file on the disc (BDMV/STREAM/*.m2ts) whole, without chapters.\nOn a disc where each .m2ts is "
        "a block with several clips, the whole block is written.",
    "LPCM → PCM (as mesmas amostras do disco)":
        "LPCM → PCM (the same samples as the disc)",
    "LPCM → FLAC (sem perdas, arquivo menor)":
        "LPCM → FLAC (lossless, smaller file)",
    "Conferir MKV":
        "Verify MKV",
    "Conferir cada MKV com o disco no fim (lê tudo de novo; mais lento)":
        "Verify each MKV against the disc at the end (reads everything again; slower)",
    "Conferir MD5":
        "Check MD5",
    "Conferir o MD5 da ISO antes (quando houver um .md5 ao lado dela)":
        "Check the ISO's MD5 first (when there is a .md5 next to it)",
    "Núcleo AC-3":
        "AC-3 core",
    "Manter o núcleo AC-3 que vem junto do Dolby TrueHD":
        "Keep the AC-3 core that comes with Dolby TrueHD",
    "Ângulo 1":
        "Angle 1",
    "Saída:":
        "Output:",
    "Pasta dos MKV":
        "MKV folder",
    "Escolher…":
        "Choose…",
    "Abrir":
        "Open",
    "Abrir a pasta dos MKV":
        "Open the MKV folder",
    "Gerar":
        "Generate",
    "Gerar os MKV":
        "Generate the MKVs",
    "Cancelar":
        "Cancel",
    "cancelando...":
        "canceling...",
    "Cancelado.":
        "Canceled.",
    "cancelado":
        "canceled",
    "ERRO: ":
        "ERROR: ",
    "erro":
        "error",
    "Abrir ISO de Blu-ray":
        "Open Blu-ray ISO",
    "Imagem de disco (*.iso *.img);;Todos os arquivos (*)":
        "Disc image (*.iso *.img);;All files (*)",
    "Pasta do Blu-ray (com BDMV) ou unidade":
        "Blu-ray folder (with BDMV) or drive",
    "Pasta para os MKV":
        "Folder for the MKVs",
    "Abrindo %s...":
        "Opening %s...",
    "✗ Não abriu":
        "✗ Did not open",
    "Não consegui abrir o disco.":
        "Could not open the disc.",
    "abrindo o disco":
        "opening the disc",
    "ISO lida direto, sem montar":
        "ISO read directly, without mounting",
    "ISO montada pelo sistema (somente leitura)":
        "ISO mounted by the system (read-only)",
    "aviso: ":
        "note: ",
    "sem MD5":
        "no MD5",
    "MD5 da ISO: será conferido com %s ao gerar":
        "ISO MD5: will be checked against %s when generating",
    "Sem arquivo .md5 ao lado da ISO.":
        "No .md5 file next to the ISO.",
    "Ângulo %d":
        "Angle %d",
    "Disco aberto: %s (%s)":
        "Disc open: %s (%s)",
    "Duplo clique para mudar o nome do MKV":
        "Double-click to change the MKV name",
    "★ Recomendada\n":
        "★ Recommended\n",
    "%d marcada%s — %s — uns %s — vai gerar %d arquivo%s":
        "%d item%s — %s — about %s — will generate %d file%s",
    "Marque pelo menos uma playlist.":
        "Tick at least one playlist.",
    "Escolha a pasta dos MKV.":
        "Choose the MKV folder.",
    "Conferindo o MD5 da ISO com %s (lê a ISO inteira)...":
        "Checking the ISO's MD5 against %s (reads the whole ISO)...",
    "conferindo o MD5 da ISO":
        "checking the ISO's MD5",
    "Não consegui calcular o MD5.":
        "Could not compute the MD5.",
    "<span style='color:#ff7b72'>✗ MD5 diferente do %s</span>":
        "<span style='color:#ff7b72'>✗ MD5 differs from %s</span>",
    "MD5 DIFERENTE: esperado %s, calculado %s":
        "DIFFERENT MD5: expected %s, computed %s",
    "O MD5 da ISO NÃO bate com o %s.\n\nesperado:  %s\ncalculado: %s\n\nA ISO pode estar corrompida (ou o .md5 é "
    "de outro arquivo). Gerar os MKV mesmo assim?":
        "The ISO's MD5 does NOT match %s.\n\nexpected: %s\ncomputed: %s\n\nThe ISO may be corrupted (or the .md5 "
        "belongs to another file). Generate the MKVs anyway?",
    "MD5 da ISO: %s":
        "ISO MD5: %s",
    "confere":
        "matches",
    "DIFERENTE do .md5":
        "DIFFERS from the .md5",
    "Gerando %d arquivo(s) (os capítulos de %d playlist(s)) em %s":
        "Generating %d file(s) (the chapters of %d playlist(s)) in %s",
    "Gerando %d arquivo(s) em %s":
        "Generating %d file(s) in %s",
    "A geração parou.":
        "Generation stopped.",
    "pronto: %d de %d conferido(s)":
        "done: %d of %d verified",
    "pronto: %d arquivo(s)":
        "done: %d file(s)",
    "Relatório salvo em %s":
        "Report saved to %s",
    "Pronto!\n\n%s\n\nRelatório: %s":
        "Done!\n\n%s\n\nReport: %s",
    "Terminou, mas nem tudo passou na conferência:\n\n%s\n\nVeja a aba Registro e o relatório %s.":
        "Finished, but not everything passed verification:\n\n%s\n\nSee the Log tab and the report %s.",
    "gerando":
        "generating",
    "Ainda está trabalhando. Cancelar e fechar?":
        "Still working. Cancel and close?",
    "(FFmpeg não encontrado: normal neste teste)":
        "(FFmpeg not found: normal in this test)",
    "Os arquivos do EternalRemux nesta pasta não combinam ou estão faltando:\n%s\n\nPasta: %s\n\nComo resolver: "
    "extraia o EternalRemux numa pasta NOVA e vazia. Todos estes precisam ser da versão %s: %s.":
        "The EternalRemux files in this folder do not match or are missing:\n%s\n\nFolder: %s\n\nHow to fix it: "
        "extract EternalRemux to a NEW, empty folder. All of these must be version %s: %s.",
    " - arquivos de versões diferentes":
        " - files from different versions",
    "Erro inesperado:\n\n":
        "Unexpected error:\n\n",
    "a ISO acaba antes do esperado (posição %d)":
        "the ISO ends earlier than expected (position %d)",
    "descritor UDF inválido no setor %d":
        "invalid UDF descriptor in sector %d",
    "não é uma ISO UDF (sem âncora no setor 256)":
        "not a UDF ISO (no anchor in sector 256)",
    "ISO sem volume lógico UDF":
        "ISO without a UDF logical volume",
    "bloco UDF de %d bytes (esperado 2048)":
        "UDF block of %d bytes (expected 2048)",
    "mapa de partição UDF desconhecido (tipo %d)":
        "unknown UDF partition map (type %d)",
    "arquivo de metadados UDF ilegível":
        "unreadable UDF metadata file",
    "bloco %d fora do arquivo de metadados":
        "block %d outside the metadata file",
    "forma de alocação UDF desconhecida (%d)":
        "unknown UDF allocation form (%d)",
    "arquivo grande demais para ler inteiro: %s":
        "file too large to read whole: %s",
    "trecho vazio: %d a %d":
        "empty stretch: %d to %d",
    "Não consegui guardar o idioma: %s":
        "Could not save the language: %s",
    # partes de frase que o programa procura ou monta
    "falta":
        "missing",
}
