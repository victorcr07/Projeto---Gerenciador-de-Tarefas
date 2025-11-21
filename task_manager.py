import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# --- VARIÁVEIS GLOBAIS e CONSTANTES ---
TAREFAS_FILE = "tarefas.json"
ARQUIVADAS_FILE = "tarefas_arquivadas.json"

tarefas: List[Dict] = []
tarefas_arquivadas_history: List[Dict] = []
next_id: int = 1

PRIORIDADES = ["URGENTE", "ALTA", "MÉDIA", "BAIXA"]
ORIGENS = ["EMAIL", "TELEFONE", "CHAMADO DO SISTEMA"]

def print_debug(msg: str):
    """
    Função auxiliar para logs de depuração. Atualmente desativada.
    """
    pass

# --- FUNÇÕES DE ARQUIVO E PERSISTÊNCIA ---

def ensure_files_exist():
    """
    Garante que os arquivos JSON de dados existam. Se não existirem, eles são
    criados com uma lista vazia ([]) para evitar erros de leitura.
    (Item EXTRA: Arquivos criados se não existirem)
    """
    print_debug("Executando a função ensure_files_exist")
    try:
        if not os.path.exists(TAREFAS_FILE):
            with open(TAREFAS_FILE, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=4)
            print_debug(f"Arquivo criado: {TAREFAS_FILE}")
        
        if not os.path.exists(ARQUIVADAS_FILE):
            with open(ARQUIVADAS_FILE, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=4)
            print_debug(f"Arquivo criado: {ARQUIVADAS_FILE}")
            
    except Exception as e:
        print(f"Erro ao garantir arquivos: {e}")

def load_data():
    """
    Carrega os dados das tarefas e tarefas arquivadas dos respectivos arquivos JSON.
    Também calcula o próximo ID disponível (next_id).
    """
    global tarefas, tarefas_arquivadas_history, next_id
    print_debug("Executando a função load_data")
    try:
        ensure_files_exist()
        
        # Carrega tarefas ativas
        with open(TAREFAS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                tarefas = []
            else:
                tarefas = [t for t in data if t.get("status") != "ARQUIVADO"]

        # Carrega tarefas arquivadas
        with open(ARQUIVADAS_FILE, "r", encoding="utf-8") as f:
            tarefas_arquivadas_history = json.load(f)
            if not isinstance(tarefas_arquivadas_history, list):
                tarefas_arquivadas_history = []
                
        # Calcula o próximo ID
        max_id = 0
        all_tasks_for_id_calc = tarefas + tarefas_arquivadas_history
        
        for t in all_tasks_for_id_calc:
            try:
                if isinstance(t.get("id"), int) and t["id"] > max_id:
                    max_id = t["id"]
            except Exception:
                continue
        next_id = max_id + 1
        print_debug(f"next_id definido como {next_id}")
        
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        tarefas = []
        tarefas_arquivadas_history = []
        next_id = 1

def save_all():
    """
    Salva o estado atual das tarefas ativas e do histórico de tarefas arquivadas
    de volta para seus respectivos arquivos JSON.
    """
    global tarefas, tarefas_arquivadas_history
    print_debug("Executando a função save_all")
    try:
        with open(TAREFAS_FILE, "w", encoding="utf-8") as f:
            json.dump(tarefas, f, ensure_ascii=False, indent=4)
        
        with open(ARQUIVADAS_FILE, "w", encoding="utf-8") as f:
            json.dump(tarefas_arquivadas_history, f, ensure_ascii=False, indent=4)
            
        print_debug("Dados salvos com sucesso.")
    except Exception as e:
        print(f"Erro ao salvar dados: {e}")

# --- FUNÇÕES AUXILIARES E VALIDAÇÕES ---

def validar_prioridade(p: str) -> Optional[str]:
    """
    Valida e normaliza a string de prioridade fornecida pelo usuário.

    Args:
        p: Prioridade fornecida (ex: 'alta', 'media').

    Returns:
        A prioridade normalizada (ex: 'ALTA', 'MÉDIA') ou None se for inválida.
    """
    print_debug("Executando a função validar_prioridade")
    if not isinstance(p, str):
        return None
    p_norm = p.strip().upper()
    if p_norm == "MEDIA":
        p_norm = "MÉDIA"
    if p_norm in PRIORIDADES:
        return p_norm
    return None

def validar_origem(o: str) -> Optional[str]:
    """
    Valida e normaliza a string de origem fornecida pelo usuário.

    Args:
        o: Origem fornecida (ex: 'email', 'chamado').

    Returns:
        A origem normalizada (ex: 'EMAIL', 'CHAMADO DO SISTEMA') ou None se for inválida.
    """
    print_debug("Executando a função validar_origem")
    if not isinstance(o, str):
        return None
    o_norm = o.strip().upper()
    if o_norm in ["E-MAIL", "E MAIL", "EMAIL"]:
        return "EMAIL"
    if o_norm in ["TELEFONE", "TEL"]:
        return "TELEFONE"
    if o_norm in ["CHAMADO", "CHAMADO DO SISTEMA", "CHAMADO_SISTEMA"]:
        return "CHAMADO DO SISTEMA"
    for org in ORIGENS:
        if o_norm == org:
            return org
    return None

def find_task_by_id(task_id: int, include_archived: bool = False) -> Optional[Dict]:
    """
    Localiza uma tarefa pelo seu ID na lista de tarefas ativas.

    Args:
        task_id: O ID da tarefa a ser encontrada.
        include_archived: Se True, busca também no histórico de arquivadas.

    Returns:
        O dicionário da tarefa ou None se não for encontrada.
    """
    print_debug(f"Executando a função find_task_by_id para ID {task_id}")
    
    for t in tarefas:
        if t.get("id") == task_id:
            return t
            
    if include_archived:
        for t in tarefas_arquivadas_history:
            if t.get("id") == task_id:
                return t
                
    return None

def format_datetime_iso(dt: datetime) -> str:
    """
    Formata um objeto datetime em uma string ISO 8601 (padrão para JSON).
    """
    print_debug("Executando a função format_datetime_iso")
    return dt.isoformat(timespec="seconds")

def parse_datetime_iso(s: str) -> Optional[datetime]:
    """
    Converte uma string ISO 8601 (de JSON) em um objeto datetime.
    """
    print_debug("Executando a função parse_datetime_iso")
    try:
        s_cleaned = s.strip().removesuffix('Z')
        return datetime.fromisoformat(s_cleaned)
    except Exception:
        return None

def calc_tempo_execucao(created_iso: str, finished_iso: str) -> Optional[timedelta]:
    """
    Calcula o tempo decorrido entre a criação e a conclusão de uma tarefa.

    Args:
        created_iso: Data/hora de criação em formato ISO 8601.
        finished_iso: Data/hora de conclusão em formato ISO 8601.

    Returns:
        Um objeto timedelta ou None se as datas forem inválidas.
    """
    print_debug("Executando a função calc_tempo_execucao")
    c = parse_datetime_iso(created_iso)
    f = parse_datetime_iso(finished_iso)
    if c and f:
        return f - c
    return None

# --- FUNÇÕES DE MANIPULAÇÃO DE TAREFAS ---

def criar_tarefa():
    """
    Solicita os dados ao usuário, valida e adiciona uma nova tarefa à lista.
    O ID é gerado automaticamente.
    """
    global tarefas, next_id
    print_debug("Executando a função criar_tarefa")
    try:
        print("\n=== CRIAR TAREFA ===")
        
        while True:
            titulo = input("Título (obrigatório): ").strip()
            if titulo:
                break
            else:
                print("Título é obrigatório. Digite um título válido.")
                
        descricao = input("Descrição (opcional): ").strip()

        print("Prioridade (opções):", ", ".join(PRIORIDADES))
        while True:
            prioridade_input = input("Prioridade (obrigatório): ")
            prioridade = validar_prioridade(prioridade_input)
            if prioridade:
                break
            else:
                print("Prioridade inválida. Use uma das opções:", ", ".join(PRIORIDADES))

        print("Origem (opções):", ", ".join(ORIGENS))
        while True:
            origem_input = input("Origem da tarefa (obrigatório): ")
            origem = validar_origem(origem_input)
            if origem:
                break
            else:
                print("Origem inválida. Use uma das opções:", ", ".join(ORIGENS))

        created_at = format_datetime_iso(datetime.now())
        tarefa = {
            "id": next_id,
            "titulo": titulo,
            "descricao": descricao,
            "prioridade": prioridade,
            "status": "PENDENTE",
            "origem": origem,
            "data_criacao": created_at,
            "data_conclusao": None
        }
        tarefas.append(tarefa)
        print(f"Tarefa criada com ID **{next_id}**.")
        next_id += 1
        
    except Exception as e:
        print(f"Erro ao criar tarefa: {e}")

def verificar_urgencia_e_pegar():
    """
    Busca a tarefa PENDENTE de maior prioridade (URGENTE > ALTA > MÉDIA > BAIXA).
    Se encontrar, muda o status da tarefa para "FAZENDO".
    """
    global tarefas
    print_debug("Executando a função verificar_urgencia_e_pegar")
    try:
        tarefas_pendentes = [t for t in tarefas if t.get("status") == "PENDENTE"]
        
        if not tarefas_pendentes:
             print("Nenhuma tarefa PENDENTE encontrada.")
             return None

        ordem_prioridades = ["URGENTE", "ALTA", "MÉDIA", "BAIXA"]
        
        for pr in ordem_prioridades:
            tarefas_por_prioridade = [t for t in tarefas_pendentes if t.get("prioridade") == pr]
            
            if tarefas_por_prioridade:
                # Pega a mais antiga daquela prioridade (primeira na lista)
                tarefa_selecionada = tarefas_por_prioridade[0] 
                
                for t in tarefas:
                    if t.get("id") == tarefa_selecionada.get("id"):
                        t["status"] = "FAZENDO"
                        print(f"Tarefa ID **{t['id']}** (Prioridade: **{pr}**) selecionada e marcada como **FAZENDO**.")
                        return t
                        
        print("Nenhuma tarefa PENDENTE encontrada.")
        return None
        
    except Exception as e:
        print(f"Erro ao verificar urgência: {e}")
        return None

def atualizar_prioridade():
    """
    Permite ao usuário buscar uma tarefa ativa por ID e alterar sua prioridade.
    """
    global tarefas
    print_debug("Executando a função atualizar_prioridade")
    try:
        print("\n=== ATUALIZAR PRIORIDADE ===")
        try:
            id_str = input("ID da tarefa a alterar: ").strip()
            task_id = int(id_str)
        except ValueError:
            print("ID inválido. Operação cancelada.")
            return
            
        t = find_task_by_id(task_id, include_archived=False) 
        
        if not t:
            print("Tarefa não encontrada na lista ATIVA.")
            return
            
        if t.get("status") in ["CONCLUÍDA", "EXCLUÍDA", "ARQUIVADO"]:
             print(f"A tarefa está com status **{t.get('status')}**. Não pode ter a prioridade alterada.")
             return

        print(f"Tarefa encontrada: [**{t['id']}**] {t['titulo']} (Prioridade atual: **{t['prioridade']}**)")
        print("Prioridades válidas:", ", ".join(PRIORIDADES))
        
        new_pr_input = input("Nova prioridade: ")
        new_pr = validar_prioridade(new_pr_input)
        
        if not new_pr:
            print("Prioridade inválida. Operação cancelada.")
            return
            
        t["prioridade"] = new_pr
        print(f"Prioridade da tarefa {t['id']} atualizada para **{new_pr}**.")
        
    except Exception as e:
        print(f"Erro ao atualizar prioridade: {e}")

def concluir_tarefa():
    """
    Muda o status de uma tarefa ativa para "CONCLUÍDA" e registra a data/hora.
    """
    global tarefas
    print_debug("Executando a função concluir_tarefa")
    try:
        print("\n=== CONCLUIR TAREFA ===")
        try:
            id_str = input("ID da tarefa a concluir: ").strip()
            task_id = int(id_str)
        except ValueError:
            print("ID inválido. Operação cancelada.")
            return
            
        t = find_task_by_id(task_id)
        
        if not t:
            print("Tarefa não encontrada na lista ATIVA.")
            return
            
        if t.get("status") == "CONCLUÍDA":
            print("Tarefa já está marcada como CONCLUÍDA.")
            return
            
        if t.get("status") == "EXCLUÍDA":
            print("Tarefa está marcada como EXCLUÍDA. Não pode ser concluída.")
            return
            
        if t.get("status") == "ARQUIVADO":
            print("Tarefa está ARQUIVADA.")
            return

        finished_at = format_datetime_iso(datetime.now())
        t["data_conclusao"] = finished_at
        t["status"] = "CONCLUÍDA"
        print(f"Tarefa **{t['id']}** marcada como **CONCLUÍDA** em **{finished_at}**.")
        
    except Exception as e:
        print(f"Erro ao concluir tarefa: {e}")

def arquivar_tarefas_antigas():
    """
    Verifica tarefas CONCLUÍDAS há mais de 7 dias. 
    Muda o status para "ARQUIVADO", move para o histórico e remove da lista ativa.
    """
    global tarefas, tarefas_arquivadas_history
    print_debug("Executando a função arquivar_tarefas_antigas")

    try:
        agora = datetime.now()
        tarefas_a_remover_ids = []
        arquivadas_hoje_ids = []
        
        tarefas_copy = tarefas[:] 
        
        for t in tarefas_copy:
            try:
                if t.get("status") == "CONCLUÍDA" and t.get("data_conclusao"):
                    data_conc = parse_datetime_iso(t["data_conclusao"])

                    if data_conc and (agora - data_conc > timedelta(days=7)):
                        
                        t["status"] = "ARQUIVADO" 

                        already = any(a.get("id") == t.get("id") for a in tarefas_arquivadas_history)
                        
                        if not already:
                            tarefas_arquivadas_history.append(t.copy()) 
                            arquivadas_hoje_ids.append(t["id"])
                        
                        tarefas_a_remover_ids.append(t["id"])

            except Exception as e:
                print(f"Erro ao processar tarefa {t.get('id')} para arquivamento: {e}")
                
        if tarefas_a_remover_ids:
            # Filtra a lista ativa, removendo as arquivadas
            tarefas = [t for t in tarefas if t.get("id") not in tarefas_a_remover_ids]
            
        if arquivadas_hoje_ids:
            print(f"Tarefas arquivadas e removidas da lista ativa (por tempo): **{arquivadas_hoje_ids}**")

            try:
                # Salva o histórico de arquivadas imediatamente
                with open(ARQUIVADAS_FILE, "w", encoding="utf-8") as f:
                    json.dump(tarefas_arquivadas_history, f, ensure_ascii=False, indent=4)
                print_debug("Arquivo de arquivadas atualizado.")
            except Exception as e:
                print(f"Erro ao salvar arquivo de arquivados: {e}")
        else:
            print_debug("Nenhuma tarefa antiga para arquivar.")

    except Exception as e:
        print(f"Erro geral ao arquivar tarefas antigas: {e}")

def excluir_tarefa_logica():
    """
    Muda o status de uma tarefa ativa para "EXCLUÍDA" (Exclusão Lógica).
    A tarefa permanece na lista ativa até ser removida manualmente ou arquivada (se fosse concluída).
    """
    global tarefas
    print_debug("Executando a função excluir_tarefa_logica")
    try:
        print("\n=== EXCLUIR TAREFA (LÓGICA) ===")
        try:
            id_str = input("ID da tarefa a excluir: ").strip()
            task_id = int(id_str)
        except ValueError:
            print("ID inválido. Operação cancelada.")
            return
            
        t = find_task_by_id(task_id)
        
        if not t:
            print("Tarefa não encontrada na lista ATIVA.")
            return
            
        if t.get("status") == "EXCLUÍDA":
            print("Tarefa já está excluída.")
            return
            
        t["status"] = "EXCLUÍDA"
        print(f"Tarefa **{task_id}** marcada como **EXCLUÍDA** (exclusão lógica).")
        
    except Exception as e:
        print(f"Erro ao excluir tarefa: {e}")

# --- FUNÇÕES DE RELATÓRIO ---

def relatorio_todas_tarefas():
    """
    Exibe todas as tarefas ativas, ordenadas por prioridade.
    Inclui cálculo do tempo de execução se estiver concluída.
    """
    global tarefas
    print_debug("Executando a função relatorio_todas_tarefas")
    try:
        print("\n=== RELATÓRIO: TODAS AS TAREFAS ATIVAS (Não Arquivadas) ===")
        if not tarefas:
            print("Nenhuma tarefa ativa registrada.")
            return
            
        priority_order = {p: i for i, p in enumerate(PRIORIDADES)}
        tarefas_ordenadas = sorted(tarefas, key=lambda t: (
            priority_order.get(t.get('prioridade', 'BAIXA'), len(PRIORIDADES)),
            t.get('id', float('inf'))
        ))

        for t in tarefas_ordenadas:
            print("-" * 60)
            print(f"ID: **{t.get('id')}**")
            print(f"Título: {t.get('titulo')}")
            print(f"Descrição: {t.get('descricao')}")
            print(f"Prioridade: **{t.get('prioridade')}**")
            print(f"Status: **{t.get('status')}**")
            print(f"Origem: {t.get('origem')}")
            print(f"Data de Criação: {t.get('data_criacao')}")
            
            dc = t.get("data_conclusao")
            if dc:
                print(f"Data de Conclusão: {dc}")
                tempo = calc_tempo_execucao(t.get("data_criacao"), dc)
                if tempo is not None:
                    dias = tempo.days
                    horas = tempo.seconds // 3600
                    minutos = (tempo.seconds % 3600) // 60
                    tempo_str = f"**{dias} dias, {horas} horas, {minutos} minutos**" if tempo.total_seconds() >= 0 else "(Tempo inválido)"
                    print(f"Tempo de Execução: {tempo_str}")
            else:
                print("Data de Conclusão: -")
                
        print("-" * 60)
        
    except Exception as e:
        print(f"Erro ao gerar relatório: {e}")

def relatorio_arquivadas():
    """
    Exibe o histórico de todas as tarefas que foram arquivadas.
    """
    global tarefas_arquivadas_history
    print_debug("Executando a função relatorio_arquivadas")
    try:
        print("\n=== RELATÓRIO: HISTÓRICO DE TAREFAS ARQUIVADAS ===")
        if not tarefas_arquivadas_history:
            print("Nenhuma tarefa no histórico de arquivadas.")
            return
            
        for t in tarefas_arquivadas_history:
            print("-" * 60)
            print(f"ID: **{t.get('id')}**")
            print(f"Título: {t.get('titulo')}")
            print(f"Prioridade: {t.get('prioridade')}")
            print(f"Status no Arquivo: **{t.get('status')}**") 
            print(f"Data de Criação: {t.get('data_criacao')}")
            print(f"Data de Conclusão: {t.get('data_conclusao')}")
            
        print("-" * 60)
        
    except Exception as e:
        print(f"Erro ao gerar relatório de arquivadas: {e}")