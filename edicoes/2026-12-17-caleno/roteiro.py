"""Daniel (canal Caleno): editor de vídeo mandado embora. Voz original em português, com legenda. Cortes conferidos pelo silêncio do áudio."""
PESSOA = dict(nome="Daniel (Caleno)", data="28/11/2026")
CRED = '<div class=i>arckhe</div><div class=g>curso grátis, direto na internet</div><div class=c>Trechos: “Sou Editor de Vídeo e perdi meu emprego para IA”<br>Caleno, YouTube, 28/11/2026</div>'
N = lambda t, *vis, op=None: dict(tipo="nei", fala=t, op=op, vis=[dict(de=a, img=b, txt=list(c)) for a, b, *c in vis])
C = lambda ini, fim, foco, *leg: dict(tipo="clip", ini=ini, fim=fim, foco=foco, leg=list(leg))
VIDEOS = {
 "lives3": dict(
  fim='<div class=p>QUAL DESSES SINAIS VOCÊ JÁ VIU NO <span class=y>SEU TRABALHO</span>?</div>' + CRED, cauda=3.5,
  manchete=["“PERDI MEU", "EMPREGO", "PARA IA”"],
  faixas=[(0, "", "EDITOR DE VÍDEO DEMITIDO"), (3, "", "OS SINAIS ANTES"), (7, "Agora", "O QUE FAZER HOJE")], blocos=[
  C(0.0, 6.75, .59, (0.0, "É isso mesmo, rapaziada."), (1.6, "Basicamente, eu fui demitido"), (4.82, "pela inteligência artificial.")),
  N("O Daniel é editor de vídeo. Ele conta que passou cerca de três anos numa empresa de publicidade e chegou a revisar os vídeos da equipe. Só que a inteligência artificial não foi a única causa. Escuta:",
    ("", "@411,414,.58", "EDITOR", "DE VÍDEO"), ("cerca de três", "@283,286,.58"), ("e chegou a", "@317,320,.57", "VIROU", "REVISOR"), ("Só que a", "card", "A IA NÃO FOI", "A ÚNICA", "CAUSA")),
  C(560.94, 569.72, .58, (560.94, "Então, a partir do segundo ano,"), (562.5, "os concorrentes entenderam"), (565.2, "e os clientes começaram"), (567.88, "a se diluir, né?")),
  N("E os sinais foram aparecendo. Ele diz que o chefe ficou distante e que pouca coisa era explicada. O pagamento, que antes vinha adiantado, passou a demorar mais. Tinha semana em que ele nem trabalhava. E teve mais um:",
    ("", "@383,386,.57", "SINAL 1", "CHEFE DISTANTE"), ("ficou distante", "@136,139,.6"), ("O pagamento", "card", "SINAL 2", "PAGAMENTO", "MAIS LENTO"), ("Tinha semana", "@853,856,.5", "SINAL 3", "MENOS TRABALHO")),
  C(790.95, 801.66, .55, (790.95, "Basicamente, o nosso chefe"), (793.0, "decidiu focar"), (795.6, "na inteligência artificial."), (797.4, "Ele fez um produto"), (799.42, "com inteligência artificial, né?")),
  N("Segundo ele, esse produto gerava e editava tudo sozinho. A noiva dele trabalhava na mesma empresa. E aí:",
    ("", "@760,763.4,.55", "GERAVA", "E EDITAVA"), ("A noiva dele", "@888,891,.48")),
  C(868.04, 872.95, .52, (868.04, "Basicamente, eu e ela"), (870.0, "fomos mandados embora"), (871.62, "no mesmo dia.")),
  N("Ele calcula que foi embora a maior parte da renda dos dois. Agora, a minha opinião: não espere o aviso. Faça três coisas hoje. Um: anote os sinais que você já viu no seu trabalho. Dois: pegue uma tarefa sua, faça com a inteligência artificial e veja onde ela erra. Ali você ainda faz falta. Três: separe um trabalho seu que possa mostrar e mande para alguém que precise disso. Tem curso grátis no arckhe ponto club, direto na internet. E me conta: qual desses sinais você já viu no seu trabalho?",
    ("", "@844,847,.5", "A RENDA", "CAIU"), ("Agora, a minha", "card", "NÃO ESPERE", "O AVISO"), ("Um: anote", "card", "1", "ANOTE", "OS SINAIS"), ("Dois: pegue", "card", "2", "TESTE A IA", "NA SUA TAREFA"), ("e veja onde", "@859.2,862.9,.5", "ONDE ELA", "ERRA?"), ("Três: separe", "card", "3", "MOSTRE O", "SEU TRABALHO"), ("e mande para", "@124.5,127,.6"), ("Tem curso", "card", "CURSO", "GRÁTIS", "ARCKHÉ AI"), ("E me conta", "card", "QUAL SINAL", "VOCÊ JÁ VIU?"), op="Agora, a minha"),
 ]),
 "lives1": dict(
  fim='<div class=p>SE O SEU TRABALHO ACABASSE AMANHÃ, QUAL SERIA O SEU <span class=y>PLANO B</span>?</div>' + CRED, cauda=3.5,
  manchete=["SUBSTITUÍDO", "PELA IA", "MAS JÁ TINHA", "UM PLANO B"],
  faixas=[(0, "", "SUBSTITUÍDO PELA IA"), (2, "", "O PLANO B DELE"), (7, "Para mim", "COMECE O SEU HOJE")], blocos=[
  C(43.25, 47.5, .6, (43.25, "Eu basicamente"), (44.4, "fui substituído"), (45.4, "pela inteligência artificial, tá?")),
  N("Esse é o Daniel, editor de vídeo. Ele e a noiva perderam o emprego no mesmo dia. Ele conta que a empresa também vinha perdendo clientes para a concorrência, então não foi só a inteligência artificial. Mas os dois já tinham percebido que algo ia mal. Olha o que fizeram:",
    ("", "@228.5,231,.6", "EDITOR", "DE VÍDEO"), ("Ele e a noiva", "card", "OS DOIS", "NO MESMO", "DIA"), ("também vinha", "@331.5,335,.57"), ("então não foi", "card", "NÃO FOI", "SÓ A IA"), ("Mas os dois", "@628,631.5,.55", "PERCEBERAM", "ANTES")),
  C(714.42, 723.64, .54, (714.42, "E aí a gente decidiu"), (716.1, "abrir a nossa própria empresa,"), (719.0, "alguns meses antes"), (721.2, "da gente ser substituída, né?")),
  N("É uma loja de itens de K-pop, como cartões com foto e canecas. Ele conta que a noiva gosta muito do assunto. Mas repara no que os dois levaram do emprego antigo:",
    ("", "card", "UMA LOJA", "DE ITENS", "DE K-POP"), ("Ele conta", "@911,914,.53"), ("Mas repara", "@1103,1106,.5", "O QUE ELES", "LEVARAM")),
  C(956.02, 963.2, .51, (956.02, "A gente usou todo o nosso"), (957.2, "conhecimento com gravação,"), (960.1, "edição e roteiro."), (961.5, "E a gente fez"), (962.14, "a nossa própria empresa.")),
  N("Eles levaram para a loja o que já sabiam. E não foi mágica: ele diz que hoje não recebe a mesma coisa, e que nas últimas semanas não entraram tantos pedidos. Mesmo assim, olha a diferença:",
    ("", "@1123.2,1126,.5", "O QUE JÁ", "SABIAM"), ("E não foi", "card", "NÃO FOI", "MÁGICA"), ("e que nas", "@943.5,946.3,.5", "MENOS", "PEDIDOS"), ("tantos pedidos", "@1073,1075.3,.53")),
  C(1062.98, 1070.76, .49, (1062.98, "Então, a gente teve um plano B."), (1065.6, "E aí, assim que o plano A"), (1066.82, "deu errado,"), (1068.3, "a gente já tinha um plano B"), (1069.58, "ali, prontinho.")),
  N("Para mim, a lição é esta: o plano B se constrói enquanto o plano A ainda funciona. E a inteligência artificial pode te ajudar. Hoje, escreva três coisas que você sabe fazer. Depois, peça para ela: quem precisa disso, e que oferta simples eu posso fazer? Aí mostre a ideia para uma pessoa de verdade, antes de gastar dinheiro. Tem curso grátis no arckhe ponto club, direto na internet. E me conta: se o seu trabalho acabasse amanhã, qual seria o seu plano B?",
    ("", "@1139,1141.5,.48"), ("se constrói", "@1032.3,1035.3,.53", "COMECE", "ANTES"), ("E a inteligência", "card", "USE A IA", "A SEU FAVOR"), ("Hoje, escreva", "card", "1", "O QUE VOCÊ", "SABE FAZER"), ("Depois, peça", "card", "2", "PERGUNTE", "PARA A IA"), ("e que oferta", "@869.9,871.95,.485", "UMA OFERTA", "SIMPLES"), ("Aí mostre", "card", "3", "MOSTRE PARA", "UMA PESSOA"), ("Tem curso", "card", "CURSO", "GRÁTIS", "ARCKHÉ AI"), ("E me conta", "card", "E O SEU", "PLANO B?"), op="Para mim"),
 ]),
}
