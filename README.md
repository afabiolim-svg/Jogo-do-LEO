# 🌲 Léo na Floresta

Jogo de aventura 3D no navegador. Explore as regiões da floresta com o Léo, colete moedas e estrelas douradas, liberte os animais presos nas jaulas e derrote os lobos para desbloquear novas fases!

<p align="center"><img src="cartaz-v2.jpg" width="360" alt="Cartaz do Léo na Floresta com QR Code para jogar"></p>

## ▶️ Jogar agora

**https://afabiolim-svg.github.io/Jogo-do-LEO/**

Nesse link o jogo roda em **modo solo**, direto no navegador — sem instalar nada. No celular, jogue na horizontal.

## 🗺️ Fases

Troque de fase pelo menu de mapa. A próxima região desbloqueia ao completar os objetivos da atual (estrelas, resgates e lobos):

- 🌲 **Floresta da Fogueira** — meta: ⭐2 · 🐰2 · 🐺2
- 🏞️ **Rio Cristalino** — meta: ⭐2 · 🐰2 · 🐺3
- 🏔️ **Montanha Gelada** — meta: ⭐3 · 🐰3 · 🐺3

## 🎮 O que fazer em cada fase

- 🪙 **Moedas** — 26 por fase, no chão e nas plataformas. Use para comprar acessórios.
- ⭐ **Estrelas douradas** — 3 escondidas em lugares altos e difíceis de alcançar.
- 🐰 **Resgates** — 3 jaulas por fase com animais da floresta para libertar (+🪙5 por resgate).
- 🐺 **Lobos** — derrote atacando ou pulando em cima deles. Ficam mais rápidos a cada fase, e você tem 5 corações de vida.
- 🎒 **Acessórios** — chapéus, óculos, mochila e capa de herói, compráveis com moedas e equipáveis no Léo. Dá pra trocar a cor da camiseta e do chapéu também.
- 🔊 **Sons** — efeitos gerados no próprio navegador, com botão 🔊/🔇 na tela que lembra a sua escolha.
- 💾 **Progresso salvo** — moedas, estrelas, resgates, fases desbloqueadas e acessórios ficam guardados no navegador.

Completar os objetivos de uma fase rende 🪙 20 moedas de bônus.

## ⌨️ Controles

- **Celular:** joystick na tela para mover, botões para pular, atacar e agir; arraste para girar a câmera.
- **PC:** `WASD`/setas para mover · `Espaço` pular · `E` atacar · `F` ação · arraste o mouse para girar a câmera.

## 👥 Jogar em rede com amigos

O multijogador roda pelo servidor local, com todos no **mesmo Wi-Fi** (até 5 jogadores):

1. Instale a dependência:

   ```bash
   pip install -r requirements.txt
   ```

2. Inicie o servidor:

   ```bash
   python servidor.py
   ```

3. O servidor mostra um endereço como `http://192.168.0.10:8080`. Todos os jogadores abrem esse mesmo endereço no celular ou PC.

No modo em rede sincronizam posição, nome, acessórios e chat — e cada jogador só aparece para quem está na mesma fase. Moedas, estrelas, resgates e lobos são de cada jogador.

### 🔒 Senha da sala (opcional)

Por padrão a sala é aberta para qualquer pessoa no Wi-Fi. Para proteger a partida, defina uma senha antes de iniciar o servidor:

```bash
SENHA_SALA=minhasenha python servidor.py
```

Quem for entrar precisa digitar a mesma senha no campo "Senha da sala" da tela inicial do jogo. Sem a senha, o servidor recusa a conexão. A senha **não** é gravada em nenhum arquivo — troque-a quando quiser, é só reiniciar o servidor com outra. Se a conexão cair, o jogo tenta reconectar sozinho (até 5 vezes) mantendo nome, fase e acessórios.

Limites de proteção do servidor: no máximo 10 mensagens de chat por minuto e 30 mensagens de posição por segundo por jogador (o excesso é descartado; abuso repetido de chat fecha a conexão).

## 📁 Arquivos

- `index.html` — o jogo completo (Three.js via CDN)
- `servidor.py` — servidor multijogador (Python + aiohttp, porta 8080, WebSocket em `/ws`)
- `requirements.txt` — dependência do servidor
