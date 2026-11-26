"""Local, curated entertainment; no AI requests or database migration."""
from random import choice

CONTENT = {
    'ti': ['O primeiro compilador de Grace Hopper foi desenvolvido no início da década de 1950.', 'O protocolo HTTP surgiu no contexto da criação da World Wide Web.', 'Um byte normalmente contém oito bits.'],
    'hardware': ['A memória cache reduz o tempo médio de acesso aos dados.', 'Uma GPU pode executar muitas operações em paralelo.'],
    'ia': ['Modelos de linguagem podem produzir respostas plausíveis, mas incorretas.', 'O teste de Turing foi proposto em 1950.'],
    'seguranca': ['Use senhas únicas e autenticação de dois fatores sempre que possível.'],
    'games': ['O jogo Pong foi lançado pela Atari em 1972.'],
    'bugs': ['Em 1947, uma mariposa foi encontrada em um relé do computador Harvard Mark II. O termo bug já existia antes disso.'],
    'humor': ['Por que o programador confundiu Halloween com Natal? Porque OCT 31 = DEC 25.'],
    'geral': ['Polvos possuem três corações.', 'A luz do Sol leva cerca de oito minutos para chegar à Terra.'],
    'desafio': ['Qual é o próximo número: 2, 4, 8, 16?\n_Resposta: 32._', 'Quanto vale 1010 em binário convertido para decimal?\n_Resposta: 10._'],
}

def random_reply(text):
    words = {'hardware':'hardware','inteligencia artificial':'ia','seguranca':'seguranca','gamer':'games','jogos':'games','bug':'bugs','piada':'humor','humor':'humor','desafio':'desafio','logica':'desafio','geral':'geral','curiosidade de ti':'ti'}
    category = next((v for k,v in words.items() if k in text), None)
    if category is None and text.startswith('/random '):
        category = text.split(maxsplit=1)[1]
    if category not in CONTENT:
        category = choice(list(CONTENT))
    return '🐾 *BYTE RANDOM*\n━━━━━━━━━━━━━━━\n' + choice(CONTENT[category]) + '\n━━━━━━━━━━━━━━━\n_Digite /random para outra surpresa._'

def is_random_request(text):
    return text.split(' ',1)[0] in ('/random','/curiosidade','/desafio') or any(x in text for x in ('me conta uma curiosidade','me conte uma curiosidade','curiosidade de ti','estou entediado','me desafia','algo aleatorio','me conta uma piada','voce sabia'))
