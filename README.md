# sm64ex (Edição PT-BR para PC)
Port nativo de PC baseado em [sm64pc/sm64ex](https://github.com/sm64pc/sm64ex) / [n64decomp/sm64](https://github.com/n64decomp/sm64), com tradução completa para Português do Brasil, suporte aprimorado a joysticks/controles e ícone nativo para Windows.

> **Aviso legal:** Nenhum asset protegido por direitos autorais ou arquivo de ROM é incluído neste repositório. Para compilar, você precisa fornecer sua própria cópia legal de `baserom.us.z64`.

## Novidades desta edição (PT-BR + Controle + Ícone)
 * **Tradução completa para PT-BR (com acentuação):** menus, tela inicial, seleção de arquivo, pausa, opções estendidas (`OPÇÕES`, `CÂMERA`, `CONTROLES`, `VÍDEO`, `ÁUDIO`, `TRAPAÇAS`), todas as 15 fases, 90 missões/estrelas e todos os 170 diálogos (`DIALOG_000`–`DIALOG_169`), com glifos acentuados gerados automaticamente no build via `tools/gen_ptbr_fonts.py`.
 * **Suporte aprimorado a Joysticks/Controles:** além de controles reconhecidos por `SDL_GameController` (Xbox, PlayStation, Switch), inclui fallback via `SDL_Joystick` para joysticks USB/DirectInput genéricos, D-Pad habilitado por padrão para navegação/movimento, vibração e suporte a `BETTERCAMERA` (câmera livre 360° no analógico direito).
 * **Ícone nativo para Windows:** ícone multi-resolução embutido no `.exe` (`win/sm64.ico` + `win/sm64.rc` via `windres`) e na barra de título/tarefas (`SDL_SetWindowIcon`).

## Como compilar no Windows (MSYS2 MinGW64)
1. Instale os pacotes no terminal **MSYS2 MinGW 64-bit**:
   ```bash
   pacman -S --needed base-devel make python3 mingw-w64-x86_64-toolchain mingw-w64-x86_64-SDL2 mingw-w64-x86_64-glew mingw-w64-x86_64-pkgconf
   ```
2. Coloque a ROM original `baserom.us.z64` na raiz do repositório.
3. Compile:
   ```bash
   make -j8 BETTERCAMERA=1 NODRAWINGDISTANCE=1 TEXTURE_FIX=1
   ```
   O executável será gerado em `build/us_pc/sm64.us.f3dex2e.exe`.

---

# sm64ex (Upstream)
Fork of [sm64-port/sm64-port](https://github.com/sm64-port/sm64-port) with additional features. 

Feel free to report bugs and contribute, but remember, there must be **no upload of any copyrighted asset**. 
Run `./extract_assets.py --clean && make clean` or `make distclean` to remove ROM-originated content.

Please contribute **first** to the [nightly branch](https://github.com/sm64pc/sm64ex/tree/nightly/). New functionality will be merged to master once they're considered to be well-tested.

*Read this in other languages: [Español](README_es_ES.md), [Português](README_pt_BR.md), [简体中文](README_zh_CN.md) or [Bahasa Melayu](README_ms_MY.md).*

## New features

 * Options menu with various settings, including button remapping.
 * Optional external data loading (so far only textures and assembled soundbanks), providing support for custom texture packs.
 * Optional analog camera and mouse look (using [Puppycam](https://github.com/FazanaJ/puppycam)).
 * Optional OpenGL1.3-based renderer for older machines, as well as the original GL2.1, D3D11 and D3D12 renderers from Emill's [n64-fast3d-engine](https://github.com/Emill/n64-fast3d-engine/).
 * Option to disable drawing distances.
 * Optional model and texture fixes (e.g. the smoke texture).
 * Skip introductory Peach & Lakitu cutscenes with the `--skip-intro` CLI option
 * Cheats menu in Options (activate with `--cheats` or by pressing L thrice in the pause menu).
 * Support for both little-endian and big-endian save files (meaning you can use save files from both sm64-port and most emulators), as well as an optional text-based save format.

Recent changes in Nightly have moved the save and configuration file path to `%HOMEPATH%\AppData\Roaming\sm64ex` on Windows and `$HOME/.local/share/sm64ex` on Linux. This behaviour can be changed with the `--savepath` CLI option.
For example `--savepath .` will read saves from the current directory (which not always matches the exe directory, but most of the time it does);
   `--savepath '!'` will read saves from the executable directory.

## Building
For building instructions, please refer to the [wiki](https://github.com/sm64pc/sm64ex/wiki).

**Make sure you have MXE first before attempting to compile for Windows on Linux and WSL. Follow the guide on the wiki.**
