"""mensagens do sistema (message/jp/GameString.bin, utf-8 em letras largas)"""
import struct
from pt_cod import largo
T='''Toque para começar
Salvando...|Não desligue o console.
A sala está cheia.|Não foi possível conectar.
Todos os dados serão|apagados e não poderão|ser recuperados. Confirma?
Sim
Não
Tem certeza?
Apagando dados...|Não desligue o console.
Aguarde...|Não desligue o console.
Não há cartão DS.|Desligue o console e|insira-o novamente.
Erro ao ler os dados.|Desligue e insira|o cartão novamente.
Há dados corrompidos e|eles serão apagados.|Aperte A para continuar.
Erro ao salvar.|Desligue e insira|o cartão novamente.
Sem uso
Sem uso
Sem uso
Salvando...|Não desligue o console.
Sem uso
Sem uso
Arquivo 1
Arquivo 2
Arquivo 3
Toque para mudar
Escolher arquivo
Novo jogo
Partida sem cartão
Partida com cartão
Procurando rivais...
Quer desconectar?
Sim
Não
Iniciar download
Enviando dados...
Esperando o jogador 1.
Conexão interrompida.|Aperte A para voltar|ao menu principal.
Sem uso
Conexão interrompida.|Aperte A para desligar|o console.
Criar sala
Entrar na sala
Começar
Esperando o rival...
Jogar com este rival?
Aguarde...
Desconectado.|Volte ao menu com OK.
Memória do console|danificada. Consulte o|manual do console.
Um erro foi detectado.|Reiniciando os dados...
Erro ao ler os dados.|Desligue o console.
Erro ao salvar.|Desligue o console.
Arquivo
Novo jogo
Jogador %d'''.split('\n')
def gera(b,t):
    S=b.split(b'\0'); assert len(T)==51 and len(S)==53; o=bytearray(); of=[]
    for i in range(52):
        of.append(len(o))
        if i==51: q=S[51]
        else: q=''.join(x if x=='%d' else largo(x) for x in __import__('re').split('(%d)',T[i].replace('|','\n'))).encode('utf8')
        o+=q+b'\0'
    o+=S[52]; assert len(o)<=len(b),(len(o),len(b)); return bytes(o),struct.pack('<52I',*of)
if __name__=='__main__':
    from base import *
    f=Fa(ES); r=gera(f.read('message/jp/GameString.bin'),f.read('message/jp/GameString.tbl')); print(len(r[0]),r[0].decode('utf8')[:400])
