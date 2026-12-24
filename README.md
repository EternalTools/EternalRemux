<p align="center"><img src="icone.png" width="128" alt="EternalRemux"></p>

# EternalRemux

> **Blu-ray → MKV with nothing lost.** Opens the ISO (or the disc folder/drive), lists the playlists, and builds an MKV with the video, audio, subtitles and chapters **exactly as they are on the disc**: nothing is re-encoded. At the end it compares the MKV with the disc, track by track, and only gives the file its final name when everything is identical.

**⬇️ The easiest way:** download **[EternalTools-Instalador.exe](https://github.com/EternalTools/EternalTools/releases/latest/download/EternalTools-Instalador.exe)**, open it and click **Install** on EternalRemux. It takes care of FFmpeg and updates, with no Python needed. If Windows warns you, click **More info ▸ Run anyway**. [About EternalTools](https://github.com/EternalTools/EternalTools).

🇧🇷 **[Leia em português](README.pt-BR.md)** (full documentation)

<!-- imagens -->
<p align="center">
  <img src="docs/en/demo.gif" alt="EternalRemux reads a Blu-ray and saves the movie as a lossless MKV" width="760">
</p>

<p align="center">
  <a href="docs/en/disco.png"><img src="docs/en/disco.png" alt="What is on the disc" title="What is on the disc" width="380"></a>
  <a href="docs/en/pronto.png"><img src="docs/en/pronto.png" alt="MKV done and verified" title="MKV done and verified" width="380"></a>
</p>

<sub>In the pictures: <i>A Trip to the Moon</i> (Georges Méliès, 1902), Brazilian music recorded between 1902 and 1914 (Internet Archive) and LibriVox narrations, all in the public domain.</sub>
<!-- /imagens -->

Part of the [EternalDub](https://github.com/EternalTools/EternalDub) family. The interface is available in English and Portuguese (top right).

- **To run it from source:** double-click `Iniciar_EternalRemux.bat`, or build the .exe with `Gerar_EXE.bat`. FFmpeg is required (`winget install Gyan.FFmpeg`).
- Discs must already be decrypted: EternalRemux does not remove copy protection.
