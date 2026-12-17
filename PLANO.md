# depoviral — plano (rascunho v0, 12/12/2026, aguardando o Nei)

Motor que transforma um **depoimento real** em vídeo 9:16 de até ~1 minuto.

## 1. A referência
"La IA destruyó mi futuro en China, y la de muchos jóvenes" — Emily Hong, 09/12/2026, 10min53, 16:9.
https://www.youtube.com/watch?v=l6BXssmS9p0 · 585.540 views e 16.493 likes em 12/12/2026.

| Tempo | O que faz | O que copiar (estrutura, nunca conteúdo) |
|---|---|---|
| 0–19 s | nome + "a IA já me substituiu" + "hoje começo do zero" | pessoa + perda logo na abertura |
| 51–62 s | "como foi?" / "esperem, já conto" | pergunta aberta que segura |
| 73 s | "também cria oportunidades" | a esperança é prometida cedo |
| 98–333 s | estudo → empresa → queda aos poucos | detalhe concreto: 8 h com o cliente, 2 h pagas |
| 346 s | "se você já recomeçou do zero, como superou?" | pergunta de verdade ao público |
| 387 s | bambu × árvore | uma imagem que a pessoa repete |
| 492 s em diante | ateliê de jade + moral | virada real |

Imagem: ~20 cortes detectados no 1º minuto (um a cada ~3 s), rosto perto, lugar real, quase nenhum texto.

## 2. CHAMADA
- publico_ja_sabe: nao · dor_ou_desejo: dor · formato: terceiro
- quem: você, que estudou e vive de uma profissão que a IA começou a fazer
- nucleo: a IA encolheu o trabalho dela, e ela achou um jeito de recomeçar
- por_que_importa: o cliente não demite; ele só passa a chamar e pagar menos
- metodo: null (é história, não método)

## 3. Vídeo piloto em formato REACT (v1, 12/12/2026; alvo 60 s)
Nei (12/12): quer o depoimento original na tela, como react. Roteiro ainda sem OK.
Manchete do quadro 0: **ELA TRABALHAVA 8 HORAS E RECEBIA POR 2** (destaque: POR 2)

| # | Tempo | Quem | Fala |
|---|---|---|---|
| 1 | 0–5 | Emily, trecho original ~8–13 s | "y ahora resulta que la inteligencia artificial ya me reemplazó" |
| 2 | 5–13 | Nei | Essa é a Emily. Ela fez mestrado em idiomas e abriu a própria empresa na China. Aí os clientes começaram a traduzir com a IA. |
| 3 | 13–20 | Emily, ~294–301 s | "si traducía dos horas y los acompañaba ocho, solo me pagaban las dos horas" |
| 4 | 20–31 | Nei | Oito horas com o cliente, duas pagas. E repara: ninguém demitiu a Emily. O cliente só foi chamando menos e pagando menos. Não foi falta de esforço dela, o trabalho é que mudou. |
| 5 | 31–35 | Nei | Ela está recomeçando, agora com peças de jade. E olha o que ela diz: |
| 6 | 35–43 | Emily, ~396–404 s | "El bambú, en cambio, resiste los vientos más fuertes porque sabe doblarse y adaptarse sin romperse" |
| 7 | 43–56 | Nei | Você não precisa largar a sua profissão. Precisa usar a IA antes que o seu cliente use sem você. Tem curso grátis no arckhe ponto club, direto na internet. E se o seu trabalho mudasse amanhã, por onde você recomeçava? |

Trechos dela: ~20 s de 653 s (~3% do original). Áudio original, legenda em PT, crédito fixo na tela e link na descrição.
Os tempos de corte são da transcrição; ajustar no ouvido na montagem.
Canais: lives7 e lives1 em PT; espanhol pela fila do ARCKHÉ AI Espanhol (nela, os trechos da Emily já estão no idioma).

## 4. O motor
1. Entrada: link público ou arquivo enviado pela pessoa.
2. inemavox baixa e transcreve; nomes e siglas são conferidos.
3. `base.md`: cada fato com trecho literal e segundo; afirmação dela é sempre atribuída a ela.
4. `ficha.yaml`: CHAMADA + 7 partes + telas.
5. `checar`: trecho existe na transcrição, fonte na tela, fecho certo. Crítico avalia gancho e emoção.
6. Corte dos trechos originais, avatar no estúdio HeyGen, imagens no Codex, render pelo motor do r7ex copiado para cá.
7. Revisor independente → bot v3 → fila do canal.

**Duração nunca reprova:** alvo 60 s; fora disso vira só aviso.

## 5. Travas
- Depoimento nunca é inventado nem "montado" com personagem. Sem fonte real, não há vídeo.
- Trecho original da pessoa falando: PODE. Proibido é gerar o rosto dela por IA, clonar a voz ou mudar o que ela disse.
- React: trechos curtos, cada um seguido de comentário do Nei; mais comentário do que trecho; preferir trechos sem música (o motor usa o som do original como está);
  autor, data e link sempre. Se o autor pedir para tirar, avisar o Nei.
- Direito autoral: estar público no YouTube não libera o uso. A citação com comentário e fonte (Lei 9.610, art. 46) reduz
  o risco, não zera; o autor ou o Content ID ainda podem reclamar.
- Depoimento enviado por aluno só entra com autorização por escrito guardada na edição.

## 6. Entrega
Repo `linnoff88-dev/depoviral` (README com o processo, PLAYBOOK.md, kit) → guia PT/EN/ES em `guia/` → piloto publicado
→ card no portal → tópico no ARCKHÉ AI.VIBE + link no MENU.
`ref/` (vídeo de terceiro, 459 MB) fica fora do git.
