# Ransomware e keylogger — análise defensiva com Python

**Desafio de cibersegurança da DIO · Estudo defensivo com dados sintéticos**

Duas estações alteram cinco documentos em 16 segundos. Em uma delas, o sistema registra um possível aviso de resgate logo depois. Na outra, há uma conversão de documentos autorizada. Como decidir qual investigar primeiro?

O projeto compara esses casos e outros dois ligados à monitoração do teclado. Um segundo exercício verifica se duas cópias fictícias preservam o conteúdo de três documentos. A opção de estudo documentado do desafio permite examinar os efeitos das ameaças sem expor dados pessoais.

[Resultados da execução](resultados.md) · [Código Python](analisar.py) · [Testes automatizados](test_analisar.py)

## O que foi executado

O programa lê [18 eventos fictícios](eventos.csv) e [duas cópias de exemplo](copias.json). Ele escreve o relatório na saída do terminal. Todos os dados foram criados para o exercício. Nenhum arquivo do usuário é alterado, nenhuma tecla é lida e nenhuma mensagem é enviada. Os eventos de segurança representam hipóteses e não foram coletados em máquinas reais.

| Estação | Evidências simuladas | Prioridade | Primeira verificação |
|---|---|---|---|
| PC-01 | Cinco documentos alterados e aviso de resgate no segundo 21 | Alta | Verificar a disponibilidade dos documentos e a extensão do impacto. |
| PC-02 | Cinco documentos alterados durante uma conversão autorizada | Revisar | Conferir se horário, processo e documentos correspondem à tarefa prevista. |
| PC-03 | Permissão de entrada, gravação local e saída bloqueada em 32 segundos | Alta | Identificar o aplicativo, quem concedeu a permissão e o destino da conexão. |
| PC-04 | Permissão de entrada associada à acessibilidade. Outro processo teve uma saída bloqueada | Revisar | Conferir a finalidade da permissão e investigar a conexão separadamente. |

## Como reproduzir

Com Python 3.9 ou superior, abra o terminal na pasta do projeto. O código usa somente a biblioteca padrão.

```bash
python3 analisar.py
python3 -m unittest -v
```

O primeiro comando exibe quatro casos e a comparação das cópias. O segundo executa 11 testes, incluindo um que compara o texto gerado com o [relatório publicado](resultados.md). No Windows, se o inicializador estiver disponível, use `py -3` em lugar de `python3`.

### Como ler os eventos

Cada linha do CSV registra o segundo contado desde o início do exercício, a estação, o identificador fictício da instância do processo, o tipo de evento e o recurso associado. A análise ordena as linhas e agrupa os eventos por estação e processo em uma janela móvel de 60 segundos, incluindo os extremos. O relatório preserva a maior prioridade atingida por categoria e o primeiro instante em que ela apareceu.

O marcador `tarefa_autorizada` fornece contexto para a revisão humana. Ele não cancela alertas automaticamente. Uma tarefa aprovada também pode produzir efeitos inesperados.

## Experimento 1 · Ransomware e disponibilidade

O ransomware pode tornar dados inacessíveis e exigir pagamento. Na modalidade que usa criptografia, a recuperação dos originais depende de um mecanismo de restauração confiável ou da chave correta e de uma ferramenta de descriptografia compatível. Um aviso de resgate é um indício de extorsão. Ele não demonstra que os arquivos foram criptografados.

A regra deste exercício sinaliza cinco documentos distintos alterados em até um minuto. Se o mesmo processo registrar depois um marcador de aviso de resgate com as cinco alterações ainda na janela, a prioridade aumenta. O programa recebe esse marcador pronto no CSV. Ele não procura mensagens no computador.

**Por que contar documentos distintos?** Um editor pode salvar o mesmo arquivo repetidamente. O teste `test_documentos_distintos` demonstra que dez gravações em um único documento não satisfazem essa regra. Já o PC-02 mostra que até cinco documentos diferentes podem pertencer a uma operação legítima.

**Limitação.** Um incidente sem aviso ou que afete poucos arquivos pode ficar fora da prioridade alta. Os limites foram escolhidos para o exercício. Em uma rede real, seria necessário conhecer o volume habitual de cada aplicação e consultar outras fontes, como alertas do antivírus e registros de acesso a compartilhamentos.

### Conferência das cópias

O JSON contém um inventário fictício de referência e duas versões candidatas à recuperação. O programa compara os nomes e os textos em memória. Os nomes terminados em `.txt` são chaves do JSON.

| Documento | Referência | Cópia A | Cópia B |
|---|---|---|---|
| agenda.txt | Reunião às 10h | Confere | Confere |
| estoque.txt | 18 cadernos | 12 cadernos | Confere |
| entrega.txt | Prazo na sexta-feira | Ausente | Confere |

A cópia A recuperaria parte dos dados, mas alguém poderia tomar uma decisão de compra com o saldo errado. A cópia B reproduz os três textos. Esse resultado depende da confiabilidade da referência e cobre somente o conteúdo representado no JSON. Uma restauração real também exigiria testar a abertura dos documentos, permissões, dependências e funcionamento dos sistemas em ambiente limpo.

## Experimento 2 · Keylogger e confidencialidade

Um keylogger registra entradas do teclado e pode expor mensagens, senhas e outros dados privados antes que uma aplicação os transmita. A coleta local e a transferência para terceiros são etapas diferentes. Um programa pode operar em segundo plano, por isso a ausência de uma janela visível é uma evidência fraca.

No PC-03, a permissão de monitoração aparece no segundo 120, a gravação no 133 e o bloqueio de saída no 152. A regra exige essa ordem temporal, na mesma estação e no mesmo processo, dentro de um minuto. O PC-04 explica o motivo da separação por processo. A ferramenta de acessibilidade e a conexão bloqueada pertencem a processos diferentes.

**O que se pode concluir?** A sequência do PC-03 justifica investigação. A permissão indica capacidade de acesso. O registro de gravação não revela o conteúdo e o bloqueio de uma conexão não prova envio por e-mail nem descarta outras transferências. A confirmação dependeria de evidências independentes, como registros de rede, do serviço de e-mail e da proteção do dispositivo.

No macOS, uma verificação defensiva é revisar os aplicativos em **Ajustes do Sistema → Privacidade e Segurança → Monitoração de Entrada** e conferir se cada permissão é compatível com a função do aplicativo. O exercício não exige conceder essa permissão.

## Prevenção e resposta

| Controle | Aplicação prática | Limite a considerar |
|---|---|---|
| Antivírus e proteção de endpoints | Manter a proteção atualizada e investigar alertas associados a processos e arquivos. | Um evento isolado pode ter causa legítima. |
| Firewall e registros de saída | Restringir conexões desnecessárias e revisar destinos incomuns por aplicativo. | O bloqueio da transmissão não impede uma coleta local. |
| Sandbox | Avaliar arquivos suspeitos em ambiente isolado sob supervisão, sem dados pessoais ou pastas compartilhadas. | Um teste sem alerta não garante que o arquivo seja seguro. |
| Menor privilégio e conscientização | Restringir gravação em pastas compartilhadas e verificar a origem de anexos e pedidos de permissão. | Uma conta legítima pode ter acessos excessivos. |
| Cópias desconectadas e versionadas | Manter cópias protegidas e testar periodicamente a restauração com amostras conhecidas. | Uma cópia sincronizada pode reproduzir alterações indesejadas. |

**Se houver sinais de dano em andamento**, a prioridade é isolar os dispositivos afetados da rede, acionar a equipe responsável e preservar evidências conforme o plano de resposta. A recuperação deve ocorrer em ambiente confiável após a contenção.

**Se houver suspeita de exposição de credenciais**, a equipe deve avaliar o período de exposição, revisar acessos, revogar sessões suspeitas e trocar as credenciais potencialmente afetadas em um dispositivo confiável. Também é importante habilitar autenticação multifator quando disponível.

## Reflexão

A falha mais fácil de perceber foi o documento ausente. A mais fácil de ignorar foi o estoque desatualizado, porque o arquivo existia e o texto parecia plausível. Esse contraste mostra por que um teste de restauração precisa verificar conteúdo.

No caso do teclado, juntar todos os eventos de uma estação atribuiria ao aplicativo de acessibilidade uma conexão feita por outro processo. Separar processos evita essa associação, mas também pode deixar de correlacionar atividades realmente relacionadas. O próximo experimento seria avaliar esses erros com uma amostra maior e casos rotulados de forma independente.

## Referências

- [MITRE ATT&CK — T1486, Data Encrypted for Impact](https://attack.mitre.org/techniques/T1486/)
- [MITRE ATT&CK — T1056.001, Keylogging](https://attack.mitre.org/techniques/T1056/001/)
- [CERT.br — Ransomware e proteção de dados](https://cartilha.cert.br/ransomware/ransomware-slides-notas.pdf)
- [CISA e MS-ISAC — Ransomware Guide](https://www.cisa.gov/sites/default/files/publications/CISA_MS-ISAC_Ransomware%20Guide_S508C_.pdf)
- [Apple — Controle o acesso à monitoração de entrada no Mac](https://support.apple.com/pt-br/guide/mac-help/mchl4cedafb6/mac)
- [Python — Testes com unittest](https://docs.python.org/pt-br/3/library/unittest.html)
