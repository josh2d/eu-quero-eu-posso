# Histórico de versões

## 1.2.3
- Novo painel fixo **Baixados** no canto superior direito, ao lado
  do título da categoria: quando um download termina, ele mostra
  o que foi baixado e a pasta específica dele (por exemplo
  `Spotify/Albuns` ou `YouTube/Videos`), com botão para abrir
  essa pasta. O pop-up de conclusão continua aparecendo.

## 1.2.2
- A área de **Registro** ficou bem maior: agora ela sobe até logo
  abaixo do cartão da categoria e ocupa todo o espaço livre da
  janela, tanto na versão normal quanto na portátil.

## 1.2.1
- Correção no modo portátil: FFmpeg e Deno agora ficam na pasta
  específica `EuQueroEuPossoPortatil/ferramentas` e são encontrados
  de verdade (antes o vídeo podia baixar sem juntar áudio e vídeo,
  com o aviso "ffmpeg is not installed").
- Ferramentas ganhou **Ver registro maior** (janela grande do log,
  com copiar tudo) e **Salvar registro (.log)** para guardar os
  erros num arquivo.

## 1.2.0
- 🌎 **Inglês no aplicativo**: seletor **PT/EN** na barra lateral traduz
  botões, telas, pop-up e mensagens. Na primeira abertura, segue o
  idioma do Windows (português continua em português; outros idiomas
  abrem em inglês) e a escolha fica salva.
- 🎒 **Modo portátil** em ZIP na página de releases: guarda tudo numa
  pastinha ao lado do executável, sem instalar nada (ótimo para pendrive).
- Descrição do repositório também em inglês (`README.en.md`).

## 1.1.8
- Correção de erro no Spotify: playlist ou música com símbolo no nome
  (por exemplo ♫) fazia o registro encher de "Logging error" e o
  download terminar como erro, mesmo com as músicas baixadas. Agora o
  aplicativo força UTF-8 nos processos e o registro sai limpo.

## 1.1.7
- O botão "Abrir pasta" do pop-up de conclusão agora abre a pasta
  específica do download: por exemplo YouTube/Videos, Instagram/Audios,
  TikTok/Videos, X/Audios ou Spotify/Playlists.

## 1.1.6
- Correção da barrinha de progresso: agora ela mostra a porcentagem
  subindo de 0% até 100% durante o download, com velocidade e tempo
  restante (antes só aparecia no final).

## 1.1.5
- Marca d'água discretinha no canto inferior direito do aplicativo:
  "Eu Quero Eu Posso • josh2d".

## 1.1.4
- Se o YouTube (ou TikTok, Instagram, X) pedir login com o erro
  "Sign in to confirm you're not a bot", o aplicativo tenta de novo
  automaticamente usando o login salvo no navegador instalado
  (Firefox, Edge, Chrome, Brave, Opera ou Vivaldi).
- Na primeira abertura, o yt-dlp já é atualizado para a versão mais nova.

## 1.1.3
- O aplicativo ganhou o nome **Eu Quero Eu Posso**.

## 1.1.1
- Barrinha de progresso de verdade: porcentagem real do download,
  velocidade, tempo restante e item atual em playlists.
  No Spotify, mostra quantas músicas já foram concluídas.

## 1.1.0
- A categoria YouTube virou **Vídeos**: YouTube, TikTok, Instagram e X,
  em MP4 ou MP3, com pastas separadas por plataforma.
- Pop-up de conclusão (ou de erro) com o som de notificação do Windows.

## 1.0.0
- Primeira versão do executável único, reunindo os downloads de
  YouTube e Spotify num aplicativo só, organizado por categorias,
  sem precisar instalar Python e sem abrir o CMD.
