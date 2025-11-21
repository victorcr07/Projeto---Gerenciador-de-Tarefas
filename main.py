import task_manager
import json

def mostrar_menu():
    """
    Exibe as opções do menu principal.
    """
    print("\n=== GERENCIADOR DE TAREFAS ===")
    print("1 - Criar Tarefa")
    print("2 - Pegar próxima tarefa por urgência (PENDENTE -> FAZENDO)")
    print("3 - Atualizar Prioridade (Apenas tarefas ATIVAS)")
    print("4 - Concluir Tarefa (FAZENDO/PENDENTE -> CONCLUÍDA)")
    print("5 - Excluir Tarefa (Exclusão Lógica -> EXCLUÍDA)")
    print("6 - Relatório: Todas as Tarefas ATIVAS")
    print("7 - Relatório: Histórico de Tarefas ARQUIVADAS")
    print("8 - Arquivar tarefas antigas (Forçar verificação e MOVER para histórico)")
    print("9 - Salvar Agora (Persistir tarefas ATIVAS e ARQUIVADAS)")
    print("0 - Sair (Salva e encerra)")

def opcao_valida(op: str) -> bool:
    """
    Verifica se a opção de menu é válida.
    """
    return op in [str(i) for i in range(0, 10)]

def menu_principal():
    """
    Loop principal do programa que exibe o menu e processa as opções do usuário.
    """
    # 1. Carrega dados e verifica arquivamento inicial
    task_manager.load_data()
    print("Inicializando... Verificando tarefas para arquivamento automático.")
    task_manager.arquivar_tarefas_antigas()
    task_manager.save_all()
    
    while True:
        mostrar_menu()
        op = input("Escolha uma opção: ").strip()
        
        if not opcao_valida(op):
            print("Opção inválida. Tente novamente.")
            continue
            
        if op == "1":
            task_manager.criar_tarefa()
        elif op == "2":
            task_manager.verificar_urgencia_e_pegar()
        elif op == "3":
            task_manager.atualizar_prioridade()
        elif op == "4":
            task_manager.concluir_tarefa()
        elif op == "5":
            task_manager.excluir_tarefa_logica()
        elif op == "6":
            task_manager.relatorio_todas_tarefas()
        elif op == "7":
            task_manager.relatorio_arquivadas()
        elif op == "8":
            print("Forçando verificação e arquivamento de tarefas antigas...")
            task_manager.arquivar_tarefas_antigas()
        elif op == "9":
            task_manager.save_all()
            print("Dados salvos forçadamente.")
            continue
        elif op == "0":
            print("Finalizando... verificando arquivo de arquivamento e salvando dados.")
            task_manager.arquivar_tarefas_antigas()
            task_manager.save_all()
            print("Dados salvos. Encerrando o programa.")
            exit(0)
            
        # Salva o estado após cada operação (exceto Sair e Salvar Agora)
        try:
            task_manager.save_all()
        except Exception as e:
            print(f"Aviso: falha ao salvar tarefas ativas automaticamente: {e}")

if __name__ == "__main__":
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\nInterrompido pelo usuário. Salvando dados antes de sair...")
        try:
            task_manager.arquivar_tarefas_antigas() 
            task_manager.save_all()
        except Exception as e:
            print(f"Aviso: Falha no salvamento seguro: {e}")
            pass
        print("Saída segura.")
        exit(0)