# No Grifo

[Universo Gryphon](https://www.universogryphon.com.br/) · [Manual ilustrado](https://github.com/Gryphon13/biblioteca-jogos/blob/main/docs/MANUAL.md) · [Recuperação](https://github.com/Gryphon13/biblioteca-jogos/blob/main/docs/RECUPERACAO.md)

O domínio **nogrifo.com.br** abre caminhos curtos para o Universo Gryphon. Para compartilhar uma publicação, use o botão na própria página. Para criar um atalho, use **Minha conta → Curadoria e aprovações → Audiência e links → Central de links**. Escolha o destino e o canal. Copie e teste sem login antes de divulgar.

## O endereço abriu, mas a imagem está errada

1. Confira se a edição está publicada e se o endereço chegou ao conteúdo correto.
2. Confira a [geração de prévias no site](https://github.com/Gryphon13/biblioteca-jogos/actions/workflows/previas.yml), depois a rotina [Cartões do No Grifo](https://github.com/Gryphon13/nogrifo/actions/workflows/cartoes.yml). O pedido inicial não garante publicação imediata.
3. Volte ao site e copie o endereço atualizado. Confira a prévia em uma conversa sem enviar. Se necessário, use a página individual completa. Aplicativos podem guardar versões antigas.

## Manutenção e recuperação

- [404.html](404.html) e [go.js](go.js) resolvem atalhos dinâmicos. Manter a cópia de [ir/go.js](https://github.com/Gryphon13/biblioteca-jogos/blob/main/ir/go.js) em sintonia. A resolução depende de JavaScript.
- [cartoes.py](cartoes.py) gera os cartões públicos. [direto.js](direto.js) abre destinos permitidos das páginas geradas. Conservar marca de canal e atribuição sem expor destinatários. Não incluir rascunhos, grupos privados ou credenciais.
- Preservar a ramificação main e as reservas de nomes, catálogo, detalhes, artes e mídias. Conferir o domínio personalizado, HTTPS e os endereços do projeto de dados. Restaurar os registros de atalhos do acervo antes de regenerar. Reutilizar nomes antigos para outro conteúdo pode quebrar links em circulação.
- A [rotina](.github/workflows/cartoes.yml) consulta obra, ensaio, extra e covers do repositório principal. A fila usa a credencial de Actions deste repositório no Vault. Há reserva nos minutos 08 e 38. Nunca testar com publicação real.
- Verificar na cópia isolada uma ficha, um ensaio, os dois Grifos, um atalho pausado, um inexistente e um antigo. Conferir título, foto, endereço final e canal. Só liberar a nova versão depois de revisar as diferenças. Não editar as páginas geradas à mão.

## Verificar a retirada de uma pauta

Com Python e a versão de Pillow indicada na rotina, rode `python3 -B -m unittest test_cartoes`. O teste usa arquivos temporários e consultas simuladas. Confira que a página retirada usa o modelo geral, que o JPEG antigo passa a ser a arte de início e que o catálogo e os detalhes deixam de listar a pauta. Uma nova aprovação deve gerar a imagem correspondente. As reservas de nomes e o histórico são preservados.
