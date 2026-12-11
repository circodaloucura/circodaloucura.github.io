# Circo da Loucura: heróis e builds

Guia interativo em português, inglês e espanhol do modo **Midway of Madness (Circo da Loucura)** do Dota 2, evento Dark Carnival, Ato 2.

A página funciona como um trailer em rolagem. A abertura se transforma enquanto você desce, cada atributo tem um capítulo próprio e cada herói entra em tela cheia com o render animado oficial, que se mexe conforme a rolagem.

## O que tem

- **31 heróis**, separados por atributo (Força, Agilidade, Inteligência e Universal) e em ordem alfabética dentro de cada um.
- **O que cada herói constrói:** antiguidades com a receita completa e todos os itens da loja que ele pode ter.
- **Habilidades** com as mudanças do evento destacadas, valores, Aghanim's Scepter e Shard, e talentos.
- **Lembranças e Aprimoramentos** de cada herói, com os valores por raridade.
- **Catálogo** com os 199 itens do modo, com busca e filtros.
- **Menu inferior** com todos os heróis visíveis, ou uma versão compacta com busca.
- **Efeito de troca de aba** próprio para cada herói.
- **Três idiomas:** português (Brasil), inglês e espanhol, com os textos do jogo em cada idioma.
- **Descrição do efeito ao passar o mouse** em qualquer item.

## Como usar

Abra a página publicada pelo GitHub Pages. Para rodar no seu computador, sirva a pasta com qualquer servidor estático. Abrir o `index.html` direto pelo arquivo não funciona, porque a página carrega os arquivos `data.*.json`. Por exemplo:

```bash
python3 -m http.server 8000
```

Depois abra `http://localhost:8000`.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `index.html` | A página inteira (HTML, CSS e JS) |
| `data.pt.json`, `data.en.json`, `data.es.json` | Heróis, habilidades, itens, Lembranças e Aprimoramentos em cada idioma |
| `sp_*.webp` | Sprites com os ícones de habilidades, itens, Lembranças e heróis |
| `r/` | Renders estáticos dos heróis |
| `v/` | Renders animados oficiais em 1080p (WebM VP9 com transparência) |
| `bg/` | Cenários de fundo de cada capítulo |
| `fx/` | Texturas de fumaça das transições |
| `tools/` | Scripts Python que geraram o `data.json` e os sprites |

## Compatibilidade

Funciona no Chrome, no Edge e no Firefox. No Safari, que não exibe vídeo WebM com transparência, os heróis aparecem com a imagem estática.

## Créditos

- **Dados do jogo:** extraídos do [MidwayWiki](https://midwaywiki.com/pt/heroes), que por sua vez os tira dos arquivos do evento.
- **Artes, renders e ícones de heróis e itens:** Valve Corporation. Dota 2 é marca registrada da Valve. Este é um projeto de fã, sem fins comerciais e sem ligação com a Valve.
- **Cenários de fundo:** gerados com GPT Image.

Os valores podem mudar com atualizações do evento. Encontrou algo errado? Abra uma issue.
