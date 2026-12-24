# 💪 Eu Quero Eu Posso

🇧🇷 Português | [🇺🇸 English](README.en.md)

**Um aplicativo simples para Windows que baixa vídeos e músicas de vários lugares, tudo organizado por categorias — num executável só, sem precisar instalar nada.**

> Eu quero, eu posso! 💪

## 💚 Programa 100% gratuito e sem fins lucrativos

> **Este programa não tem nenhum tipo de lucro — e não pode ter.** Ele é gratuito, não tem anúncios, não vende nada e não cobra de ninguém. **É proibido vender este programa ou cobrar qualquer valor por ele.** Se alguém tentar te cobrar pelo Eu Quero Eu Posso, não pague: ele é de graça, aqui neste repositório.

> ⚖️ **Uso responsável:** baixe apenas conteúdo que você tem o direito de baixar — vídeos e músicas seus, de domínio público, com licença livre ou com permissão do criador. Respeite os termos de uso de cada plataforma e os direitos autorais dos artistas. Este aplicativo é gratuito, sem anúncios, e não é afiliado a nenhuma das plataformas citadas.

---

## ⚠️ AVISO IMPORTANTE: NÃO USE VPN

> **Não baixe com VPN ligada!** Com VPN, o YouTube (e outros sites) pode achar que você é um robô e bloquear o download com o erro:
>
> `Sign in to confirm you're not a bot`
>
> Desligue a VPN antes de baixar. Se o erro aparecer mesmo sem VPN, faça login no YouTube pelo Edge ou Firefox, feche o navegador e tente de novo — o aplicativo tenta outra vez sozinho usando o seu login do navegador.

---

## ✨ O que o aplicativo faz

### 🎬 Vídeos
Baixe de **YouTube, TikTok, Instagram e X** (antigo Twitter):

- Vídeo ou playlist em **MP4**
- Só o áudio em **MP3 320 kbps**
- Cada plataforma salva na sua pastinha: `YouTube\Videos`, `TikTok\Videos`, `Instagram\Videos`, `X\Videos` (e o mesmo para os áudios)

### 🎵 Spotify
- Uma **música**, uma **playlist** inteira ou um **álbum**
- Qualidade do MP3 à sua escolha: **320k, 256k, 192k ou 128k**
- Interface web do spotDL para quem prefere colar os links no navegador
- Playlists e álbuns vão para subpastas com o nome deles

### 🛠️ Ferramentas
- Baixar e atualizar as dependências com um clique
- Reparar a instalação se algo der errado
- Ver as versões instaladas
- Trocar a pasta onde os downloads são salvos

### 💡 Detalhes que fazem diferença
- **Barrinha de progresso de verdade**, com porcentagem, velocidade e tempo restante
- **Pop-up de conclusão com som** de notificação do Windows quando o download termina
- Se o site pedir login, o aplicativo **tenta de novo sozinho** usando o login do seu navegador
- Interface escura, simples e organizada por categorias
- 🌎 **Português e inglês**: seletor **PT/EN** na barra lateral (na primeira vez, segue o idioma do Windows)

---

## 🎥 Veja funcionando

https://github.com/user-attachments/assets/8c976633-f282-46bb-a836-f9e7dcf7be09

---

## 🚀 Como usar

1. Baixe o **`EuQueroEuPosso.exe`** na página de [Releases](../../releases).
   - 🎒 **Modo portátil:** baixe o **`EuQueroEuPosso-PORTATIL.zip`**, extraia numa pasta ou pendrive e abra o executável de dentro. Ele guarda tudo numa pastinha ao lado dele, sem instalar nada no computador.
2. Dê dois cliques nele. **Não precisa instalar Python nem nada** — o executável já leva tudo dentro dele.
3. Na primeira vez, ele se prepara por menos de um minuto e baixa o que falta (FFmpeg e Deno). Nas próximas, abre direto.
4. Escolha a categoria, cole o link e clique em **Baixar**. É isso!

> 💡 Como o executável não tem assinatura digital, o Windows pode mostrar a tela azul do SmartScreen na primeira vez. Clique em **"Mais informações" → "Executar assim mesmo"**.

### Requisitos
- Windows 64 bits
- Internet (para baixar os arquivos e, na primeira vez, as dependências)
- **Sem VPN ligada** durante os downloads (veja o aviso no topo)

---

## ❓ Problemas comuns

**"Sign in to confirm you're not a bot"**
O YouTube pediu login. Desligue a VPN, faça login no YouTube pelo Edge ou Firefox, feche o navegador e tente de novo. O aplicativo tenta automaticamente com o seu login.

**Instagram não baixou**
Conteúdo privado ou que pede login pode não baixar. Faça login no Instagram pelo navegador e tente de novo.

**O Windows bloqueou o executável**
É o SmartScreen, porque o aplicativo é novo e sem assinatura digital. Clique em "Mais informações" → "Executar assim mesmo".

**Algo parou de funcionar**
Vá em **Ferramentas → Atualizar tudo**. Se continuar, use **Ferramentas → Reparar instalação**.

---

## 🔧 Para quem quer ver o código

- `app.py` — o aplicativo (Python + Tkinter), organizado nas categorias Vídeos, Spotify e Ferramentas
- `launcher.c` — o lançador do executável único: na primeira abertura, extrai o aplicativo embutido para `AppData\Local` e abre sem janela de CMD

---

## 🙏 Créditos e referências

O **Eu Quero Eu Posso** nasceu juntando arquivos `.bat` que já usavam comandos de projetos de código aberto. O aplicativo organiza tudo numa interface simples, mas quem faz o trabalho pesado de baixar são esses projetos — todos os créditos a quem os criou e mantém:

| Projeto | O que ele faz aqui | GitHub / site oficial |
|---|---|---|
| **yt-dlp** | Baixa os vídeos e áudios do YouTube, TikTok, Instagram e X | [github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **spotDL** | Baixa músicas, playlists e álbuns do Spotify | [github.com/spotDL/spotify-downloader](https://github.com/spotDL/spotify-downloader) |
| **FFmpeg** | Converte e junta vídeo e áudio, e gera os MP3 | [ffmpeg.org](https://ffmpeg.org) · [github.com/FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) |
| **Deno** | Ambiente JavaScript que o yt-dlp usa para falar com o YouTube | [github.com/denoland/deno](https://github.com/denoland/deno) |
| **Python + Tkinter** | A linguagem e a biblioteca da interface do aplicativo | [python.org](https://www.python.org) |
| **miniz** | Biblioteca que extrai o aplicativo embutido no executável | [github.com/richgel999/miniz](https://github.com/richgel999/miniz) |

Muito obrigado a todas as pessoas que criam e mantêm esses projetos! 💪

As licenças de cada projeto estão reunidas em [LICENCAS.md](LICENCAS.md).

---

## ⚖️ Aviso

Use o aplicativo apenas para baixar conteúdo que você tem o direito de baixar: conteúdo seu, de domínio público, com licença livre (como Creative Commons) ou com permissão do criador. Respeite os termos de uso de cada plataforma e os direitos autorais dos artistas e criadores. Quem usa o aplicativo é responsável pelo conteúdo que baixa com ele.
