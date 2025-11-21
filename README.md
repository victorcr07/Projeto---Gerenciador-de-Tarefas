GERENCIADOR DE TAREFAS POR PRIORIDADE

Este é um sistema simples de gerenciamento de tarefas desenvolvido em Python, focado na persistência de dados via arquivos JSON e na priorização de tarefas por urgência. Ideal para simular um sistema de tickets ou chamados onde a próxima ação é sempre ditada pela prioridade.

---

FUNCIONALIDADES PRINCIPAIS

Funcionalidade: Persistência de Dados
Descrição: Todas as tarefas (ativas e arquivadas) são salvas em arquivos JSON (tarefas.json e tarefas_arquivadas.json) e recarregadas na inicialização.

Funcionalidade: Priorização
Descrição: Utiliza um sistema de prioridades fixas (URGENTE, ALTA, MÉDIA, BAIXA).

Funcionalidade: Fluxo de Status
Descrição: Gerencia o estado das tarefas: PENDENTE, FAZENDO, CONCLUÍDA e EXCLUÍDA (exclusão lógica).

Funcionalidade: Arquivamento Automático
Descrição: Tarefas CONCLUÍDAS são automaticamente movidas para um arquivo de histórico após 7 dias.

Funcionalidade: Relatórios
Descrição: Geração de relatórios de tarefas ativas (ordenadas por prioridade) e do histórico de arquivadas.

---

AÇÕES DO MENU

O sistema é operado através de um menu de console com as seguintes ações:

Opção 1: Criar Tarefa (Status inicial: PENDENTE)
Opção 2: Pegar Próxima Tarefa (PENDENTE muda para FAZENDO)
Opção 3: Atualizar Prioridade (Apenas tarefas ATIVAS)
Opção 4: Concluir Tarefa (FAZENDO / PENDENTE muda para CONCLUÍDA)
Opção 5: Excluir Tarefa (Exclusão Lógica, muda para EXCLUÍDA)
Opção 8: Arquivar tarefas antigas (Força a verificação e move CONCLUÍDAS para histórico/ARQUIVADO)
Opção 9: Salvar Agora (Persiste tarefas ATIVAS e ARQUIVADAS em JSON)
Opção 0: Sair (Salva e encerra)

---

COMO FUNCIONA (RESUMO TÉCNICO)

O projeto é dividido em dois módulos principais.

task_manager.py:
- Lógica Central: Contém todas as funções de manipulação de tarefas (criação, atualização, conclusão, arquivamento).
- JSON I/O: Responsável por ler (load_data) e escrever (save_all) os dados, garantindo que os arquivos JSON sejam criados se não existirem.
- Priorização: A função de Pegar Próxima Tarefa itera pelas tarefas PENDENTES na ordem URGENTE, ALTA, MÉDIA, BAIXA e seleciona a mais antiga da maior prioridade encontrada.

main.py:
- Interface: Contém o loop principal do menu e as chamadas para as funções do task_manager.
- Inicialização: Na inicialização, ele carrega os dados e verifica se há tarefas antigas para arquivamento antes de exibir o menu.
