"""
Gerenciador de Contas Bancárias usando Árvore Rubro-Negra (Red-Black Tree)

Requisitos atendidos:
- Inserção/remoção/busca/listagem (in-order) com balanceamento Rubro-Negro
- Simulação de transferências (bônus) com histórico ordenado
- Persistência em arquivos (JSON para contas, CSV para histórico)
- Menu interativo em terminal

Autor(es): Julia Farias, ...
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List, Tuple, Callable
import json
import csv
import os
from datetime import datetime

# ==============================
# Modelo de domínio (Conta)
# ==============================
@dataclass
class Conta:
    numero: int            # chave (key) na RBT
    titular: str
    saldo: float

# ==============================
# Árvore Rubro-Negra (implementação manual)
# ==============================
class Cor:
    VERMELHO = True
    PRETO = False

class No:
    # Nó da RBT
    def __init__(self, key: int, conta: Conta, cor: bool = Cor.VERMELHO):
        self.key = key
        self.conta = conta
        self.cor = cor
        self.esq: Optional[No] = None
        self.dir: Optional[No] = None
        self.pai: Optional[No] = None

class RBT:
    # Árvore Rubro-Negra com sentinela NIL para simplificar casos
    def __init__(self):
        self.NIL = No(key=-1, conta=Conta(-1, "NIL", 0.0), cor=Cor.PRETO)
        self.raiz: No = self.NIL

    # ---------- Utilitários ----------
    def _eh_vermelho(self, x: No) -> bool:
        return x is not None and x != self.NIL and x.cor == Cor.VERMELHO

    def _esq_rotate(self, x: No):
        # Rotação à esquerda
        y = x.dir
        x.dir = y.esq
        if y.esq != self.NIL:
            y.esq.pai = x
        y.pai = x.pai
        if x.pai == self.NIL or x.pai is None:
            self.raiz = y
        elif x == x.pai.esq:
            x.pai.esq = y
        else:
            x.pai.dir = y
        y.esq = x
        x.pai = y

    def _dir_rotate(self, x: No):
        # Rotação à direita
        y = x.esq
        x.esq = y.dir
        if y.dir != self.NIL:
            y.dir.pai = x
        y.pai = x.pai
        if x.pai == self.NIL or x.pai is None:
            self.raiz = y
        elif x == x.pai.dir:
            x.pai.dir = y
        else:
            x.pai.esq = y
        y.dir = x
        x.pai = y

    def _transplante(self, u: No, v: No):
        # Substitui u por v na árvore
        if u.pai is None or u.pai == self.NIL:
            self.raiz = v
        elif u == u.pai.esq:
            u.pai.esq = v
        else:
            u.pai.dir = v
        v.pai = u.pai

    def _minimo(self, x: No) -> No:
        # Retorna o menor nó na subárvore de x
        while x.esq != self.NIL:
            x = x.esq
        return x

    # ---------- Inserção ----------
    def inserir(self, conta: Conta):
        # Inserção estilo BST + fixup RBT
        key = conta.numero
        novo = No(key, conta, cor=Cor.VERMELHO)
        novo.esq = self.NIL
        novo.dir = self.NIL

        y = self.NIL
        x = self.raiz
        while x != self.NIL:
            y = x
            if novo.key < x.key:
                x = x.esq
            elif novo.key > x.key:
                x = x.dir
            else:
                # chave já existe -> atualiza dados da conta (opção de projeto)
                x.conta = conta
                return
        novo.pai = y
        if y == self.NIL:
            self.raiz = novo
        elif novo.key < y.key:
            y.esq = novo
        else:
            y.dir = novo

        self._inserir_fixup(novo)

    def _inserir_fixup(self, z: No):
        # Repara violações após inserir
        while z.pai and z.pai.cor == Cor.VERMELHO:
            if z.pai == z.pai.pai.esq:
                y = z.pai.pai.dir
                if self._eh_vermelho(y):
                    # Caso 1: tio vermelho -> recoloração
                    z.pai.cor = Cor.PRETO
                    y.cor = Cor.PRETO
                    z.pai.pai.cor = Cor.VERMELHO
                    z = z.pai.pai
                else:
                    if z == z.pai.dir:
                        # Caso 2: triangulo -> rotação esquerda
                        z = z.pai
                        self._esq_rotate(z)
                    # Caso 3: linha -> rotação direita
                    z.pai.cor = Cor.PRETO
                    z.pai.pai.cor = Cor.VERMELHO
                    self._dir_rotate(z.pai.pai)
            else:
                # simétrico
                y = z.pai.pai.esq
                if self._eh_vermelho(y):
                    z.pai.cor = Cor.PRETO
                    y.cor = Cor.PRETO
                    z.pai.pai.cor = Cor.VERMELHO
                    z = z.pai.pai
                else:
                    if z == z.pai.esq:
                        z = z.pai
                        self._dir_rotate(z)
                    z.pai.cor = Cor.PRETO
                    z.pai.pai.cor = Cor.VERMELHO
                    self._esq_rotate(z.pai.pai)
        self.raiz.cor = Cor.PRETO

    # ---------- Remoção ----------
    def remover(self, key: int) -> bool:
        # Remove nó pela chave; retorna True se removeu
        z = self.buscar_no(key)
        if z is None:
            return False
        y = z
        y_cor_original = y.cor
        if z.esq == self.NIL:
            x = z.dir
            self._transplante(z, z.dir)
        elif z.dir == self.NIL:
            x = z.esq
            self._transplante(z, z.esq)
        else:
            y = self._minimo(z.dir)
            y_cor_original = y.cor
            x = y.dir
            if y.pai == z:
                x.pai = y
            else:
                self._transplante(y, y.dir)
                y.dir = z.dir
                y.dir.pai = y
            self._transplante(z, y)
            y.esq = z.esq
            y.esq.pai = y
            y.cor = z.cor
        if y_cor_original == Cor.PRETO:
            self._remover_fixup(x)
        return True

    def _remover_fixup(self, x: No):
        # Repara dupla-preto após remoção
        while x != self.raiz and x.cor == Cor.PRETO:
            if x == x.pai.esq:
                w = x.pai.dir
                if self._eh_vermelho(w):
                    # Caso 1
                    w.cor = Cor.PRETO
                    x.pai.cor = Cor.VERMELHO
                    self._esq_rotate(x.pai)
                    w = x.pai.dir
                if w.esq.cor == Cor.PRETO and w.dir.cor == Cor.PRETO:
                    # Caso 2
                    w.cor = Cor.VERMELHO
                    x = x.pai
                else:
                    if w.dir.cor == Cor.PRETO:
                        # Caso 3
                        w.esq.cor = Cor.PRETO
                        w.cor = Cor.VERMELHO
                        self._dir_rotate(w)
                        w = x.pai.dir
                    # Caso 4
                    w.cor = x.pai.cor
                    x.pai.cor = Cor.PRETO
                    w.dir.cor = Cor.PRETO
                    self._esq_rotate(x.pai)
                    x = self.raiz
            else:
                # simétrico
                w = x.pai.esq
                if self._eh_vermelho(w):
                    w.cor = Cor.PRETO
                    x.pai.cor = Cor.VERMELHO
                    self._dir_rotate(x.pai)
                    w = x.pai.esq
                if w.dir.cor == Cor.PRETO and w.esq.cor == Cor.PRETO:
                    w.cor = Cor.VERMELHO
                    x = x.pai
                else:
                    if w.esq.cor == Cor.PRETO:
                        w.dir.cor = Cor.PRETO
                        w.cor = Cor.VERMELHO
                        self._esq_rotate(w)
                        w = x.pai.esq
                    w.cor = x.pai.cor
                    x.pai.cor = Cor.PRETO
                    w.esq.cor = Cor.PRETO
                    self._dir_rotate(x.pai)
                    x = self.raiz
        x.cor = Cor.PRETO

    # ---------- Busca e travessias ----------
    def buscar_no(self, key: int) -> Optional[No]:
        # Busca nó pela chave
        x = self.raiz
        while x != self.NIL:
            if key < x.key:
                x = x.esq
            elif key > x.key:
                x = x.dir
            else:
                return x
        return None

    def buscar(self, key: int) -> Optional[Conta]:
        no = self.buscar_no(key)
        return no.conta if no else None

    def _inorder(self, x: No, visita: Callable[[No], None]):
        if x != self.NIL:
            self._inorder(x.esq, visita)
            visita(x)
            self._inorder(x.dir, visita)

    def inorder(self) -> List[Conta]:
        # Lista contas em ordem crescente da chave
        res: List[Conta] = []
        self._inorder(self.raiz, lambda n: res.append(n.conta))
        return res

    # (Opcional) pré e pós-ordem, caso queira no relatório
    def _preorder(self, x: No, visita: Callable[[No], None]):
        if x != self.NIL:
            visita(x); self._preorder(x.esq, visita); self._preorder(x.dir, visita)

    def _postorder(self, x: No, visita: Callable[[No], None]):
        if x != self.NIL:
            self._postorder(x.esq, visita); self._postorder(x.dir, visita); visita(x)

    # ---------- Visualização e Validação ----------
    def visualizar_arvore(self) -> str:
        # Retorna representação textual da árvore (horizontal)
        if self.raiz == self.NIL:
            return "(árvore vazia)"
        
        linhas = []
        self._visualizar_rec(self.raiz, "", True, linhas)
        return "\n".join(linhas)
    
    def _visualizar_rec(self, no: No, prefixo: str, eh_ultimo: bool, linhas: List[str]):
        # Helper recursivo para visualização
        if no == self.NIL:
            return
        
        # Símbolos para representar a estrutura
        marcador = "└── " if eh_ultimo else "├── "
        cor_simbolo = "🔴" if no.cor == Cor.VERMELHO else "⚫"
        linhas.append(f"{prefixo}{marcador}{cor_simbolo} [{no.key}] ({no.conta.titular[:15]})")
        
        # Ajusta prefixo para próximo nível
        novo_prefixo = prefixo + ("    " if eh_ultimo else "│   ")
        
        # Processa filhos (direita primeiro para visualização top-down)
        # Para BST, direita = maior (acima), esquerda = menor (abaixo)
        if no.dir != self.NIL:
            self._visualizar_rec(no.dir, novo_prefixo, no.esq == self.NIL, linhas)
        if no.esq != self.NIL:
            self._visualizar_rec(no.esq, novo_prefixo, True, linhas)
    
    def _altura_negros(self, x: No) -> int:
        # Retorna a altura negra de um nó (quantidade de nós pretos até uma folha)
        if x == self.NIL:
            return 0
        altura_esq = self._altura_negros(x.esq)
        altura_dir = self._altura_negros(x.dir)
        altura = max(altura_esq, altura_dir)
        return altura + (1 if x.cor == Cor.PRETO else 0)
    
    def validar_rbt(self) -> Tuple[bool, List[str]]:
        # Valida todas as propriedades de uma RBT e retorna (é_válida, lista_de_erros)
        erros = []
        
        # Propriedade 1: Raiz é preta
        if self.raiz != self.NIL and self.raiz.cor != Cor.PRETO:
            erros.append("❌ PROPRIEDADE 1 VIOLADA: A raiz deve ser preta")
        else:
            erros.append("✓ Propriedade 1: Raiz é preta")
        
        # Propriedade 2: Toda folha (NIL) é preta (já garantida pela implementação)
        erros.append("✓ Propriedade 2: Folhas (NIL) são pretas")
        
        # Propriedade 3: Se um nó é vermelho, ambos os filhos são pretos
        violacao_3 = self._verificar_propriedade_3(self.raiz)
        if violacao_3:
            erros.append(f"❌ PROPRIEDADE 3 VIOLADA: {violacao_3}")
        else:
            erros.append("✓ Propriedade 3: Filhos de nó vermelho são pretos")
        
        # Propriedade 4: Todos os caminhos têm a mesma altura negra
        altura_negros, violacao_4 = self._verificar_altura_negros(self.raiz)
        if violacao_4:
            erros.append(f"❌ PROPRIEDADE 4 VIOLADA: {violacao_4}")
        else:
            erros.append(f"✓ Propriedade 4: Altura negra uniforme (altura = {altura_negros})")
        
        # Propriedade 5: É uma BST válida
        violacao_bst = self._verificar_bst(self.raiz)
        if violacao_bst:
            erros.append(f"❌ PROPRIEDADE BST VIOLADA: {violacao_bst}")
        else:
            erros.append("✓ Propriedade BST: Ordem dos nós está correta")
        
        return len([e for e in erros if "❌" in e]) == 0, erros
    
    def _verificar_propriedade_3(self, x: No) -> Optional[str]:
        # Verifica se filhos de nó vermelho são pretos
        if x == self.NIL:
            return None
        
        if self._eh_vermelho(x):
            if self._eh_vermelho(x.esq):
                return f"Nó vermelho [{x.key}] tem filho esquerdo vermelho [{x.esq.key}]"
            if self._eh_vermelho(x.dir):
                return f"Nó vermelho [{x.key}] tem filho direito vermelho [{x.dir.key}]"
        
        erro_esq = self._verificar_propriedade_3(x.esq)
        if erro_esq:
            return erro_esq
        return self._verificar_propriedade_3(x.dir)
    
    def _verificar_altura_negros(self, x: No) -> Tuple[int, Optional[str]]:
        # Verifica se altura negra é uniforme em todos os caminhos
        if x == self.NIL:
            return 1, None  # NIL conta como preto
        
        altura_esq, erro_esq = self._verificar_altura_negros(x.esq)
        if erro_esq:
            return -1, erro_esq
        
        altura_dir, erro_dir = self._verificar_altura_negros(x.dir)
        if erro_dir:
            return -1, erro_dir
        
        if altura_esq != altura_dir:
            return -1, f"Nó [{x.key}]: altura negra esquerda ({altura_esq}) != direita ({altura_dir})"
        
        # Retorna altura negra deste nó
        altura = altura_esq + (1 if x.cor == Cor.PRETO else 0)
        return altura, None
    
    def _verificar_bst(self, x: No, min_val: Optional[int] = None, max_val: Optional[int] = None) -> Optional[str]:
        # Verifica se a árvore mantém propriedade BST
        if x == self.NIL:
            return None
        
        if min_val is not None and x.key <= min_val:
            return f"Nó [{x.key}] viola BST: chave <= {min_val} (deve ser >)"
        if max_val is not None and x.key >= max_val:
            return f"Nó [{x.key}] viola BST: chave >= {max_val} (deve ser <)"
        
        erro_esq = self._verificar_bst(x.esq, min_val, x.key)
        if erro_esq:
            return erro_esq
        
        return self._verificar_bst(x.dir, x.key, max_val)
    
    def estatisticas(self) -> dict:
        # Retorna estatísticas da árvore
        if self.raiz == self.NIL:
            return {
                "total_nos": 0,
                "altura_total": 0,
                "altura_negra": 0,
                "nos_vermelhos": 0,
                "nos_pretos": 0
            }
        
        def contar_nos(x: No) -> int:
            if x == self.NIL:
                return 0
            return 1 + contar_nos(x.esq) + contar_nos(x.dir)
        
        def altura_total(x: No) -> int:
            if x == self.NIL:
                return 0
            return 1 + max(altura_total(x.esq), altura_total(x.dir))
        
        def contar_por_cor(x: No) -> Tuple[int, int]:
            if x == self.NIL:
                return 0, 0
            vermelhos, pretos = contar_por_cor(x.esq)
            v_dir, p_dir = contar_por_cor(x.dir)
            vermelhos += v_dir
            pretos += p_dir
            if x.cor == Cor.VERMELHO:
                vermelhos += 1
            else:
                pretos += 1
            return vermelhos, pretos
        
        total = contar_nos(self.raiz)
        altura = altura_total(self.raiz) - 1  # -1 porque conta NIL
        altura_negra = self._altura_negros(self.raiz)
        vermelhos, pretos = contar_por_cor(self.raiz)
        
        return {
            "total_nos": total,
            "altura_total": altura,
            "altura_negra": altura_negra,
            "nos_vermelhos": vermelhos,
            "nos_pretos": pretos
        }

# ==============================
# Persistência (contas e histórico)
# ==============================
CONTAS_ARQ = "contas.json"
HIST_ARQ = "transferencias.csv"

class Persistencia:
    # Salva e carrega dados simples em disco
    @staticmethod
    def salvar_contas(rbt: RBT):
        # Salva contas em JSON (ordenado pela chave)
        contas = [c.__dict__ for c in rbt.inorder()]
        with open(CONTAS_ARQ, "w", encoding="utf-8") as f:
            json.dump(contas, f, ensure_ascii=False, indent=2)

    @staticmethod
    def carregar_contas(rbt: RBT):
        if not os.path.exists(CONTAS_ARQ):
            return
        with open(CONTAS_ARQ, "r", encoding="utf-8") as f:
            try:
                contas = json.load(f)
                for c in contas:
                    conta = Conta(int(c["numero"]), c["titular"], float(c["saldo"]))
                    rbt.inserir(conta)
            except json.JSONDecodeError:
                # arquivo corrompido -> ignora
                pass

    @staticmethod
    def registrar_transferencia(origem: int, destino: int, valor: float):
        # Anexa linha no CSV com timestamp (ISO) -> já fica ordenável
        cabecalho = ["timestamp", "origem", "destino", "valor"]
        existe = os.path.exists(HIST_ARQ)
        with open(HIST_ARQ, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if not existe:
                w.writerow(cabecalho)
            w.writerow([datetime.now().isoformat(timespec="seconds"), origem, destino, f"{valor:.2f}"])

    @staticmethod
    def listar_transferencias_ordenadas() -> List[Tuple[str, int, int, float]]:
        # Lê o CSV e retorna ordenado por timestamp
        if not os.path.exists(HIST_ARQ):
            return []
        linhas = []
        with open(HIST_ARQ, "r", encoding="utf-8") as f:
            r = csv.DictReader(f)
            for row in r:
                linhas.append((row["timestamp"], int(row["origem"]), int(row["destino"]), float(row["valor"])) )
        # Ordena por timestamp (string ISO já ordena corretamente)
        linhas.sort(key=lambda x: x[0])
        return linhas

# ==============================
# Operações de alto nível (serviços)
# ==============================
class Banco:
    def __init__(self):
        self.rbt = RBT()
        Persistencia.carregar_contas(self.rbt)  # carrega na inicialização

    def criar_conta(self, numero: int, titular: str, saldo: float = 0.0) -> None:
        # Cria/atualiza conta e salva
        conta = Conta(numero, titular, saldo)
        self.rbt.inserir(conta)
        Persistencia.salvar_contas(self.rbt)

    def remover_conta(self, numero: int) -> bool:
        # Remove conta por número
        ok = self.rbt.remover(numero)
        if ok:
            Persistencia.salvar_contas(self.rbt)
        return ok

    def buscar_conta(self, numero: int) -> Optional[Conta]:
        return self.rbt.buscar(numero)

    def listar_contas(self) -> List[Conta]:
        return self.rbt.inorder()

    def transferir(self, origem: int, destino: int, valor: float) -> bool:
        # Transfere entre contas (bônus)
        if valor <= 0:
            return False
        co = self.rbt.buscar(origem)
        cd = self.rbt.buscar(destino)
        if not co or not cd:
            return False
        if co.saldo < valor:
            return False
        # Atualiza saldos
        co.saldo -= valor
        cd.saldo += valor
        # Reinsere nós para garantir persistência das alterações
        self.rbt.inserir(co)
        self.rbt.inserir(cd)
        Persistencia.salvar_contas(self.rbt)
        Persistencia.registrar_transferencia(origem, destino, valor)
        return True

    def listar_historico(self) -> List[Tuple[str, int, int, float]]:
        return Persistencia.listar_transferencias_ordenadas()
    
    def visualizar_arvore(self) -> str:
        return self.rbt.visualizar_arvore()
    
    def validar_rbt(self) -> Tuple[bool, List[str]]:
        return self.rbt.validar_rbt()
    
    def estatisticas(self) -> dict:
        return self.rbt.estatisticas()

# ==============================
# Interface de Linha de Comando (menu)
# ==============================

def ler_int(msg: str) -> int:
    while True:
        try:
            return int(input(msg).strip())
        except ValueError:
            print("Entrada inválida. Tente novamente.")

def ler_float(msg: str) -> float:
    while True:
        try:
            return float(input(msg).strip().replace(",", "."))
        except ValueError:
            print("Entrada inválida. Tente novamente.")


def menu():
    banco = Banco()
    op = -1
    while op != 0:
        print("\n===== GERENCIADOR DE CONTAS (ÁRVORE RUBRO-NEGRA) =====")
        print("1) Criar/Atualizar conta")
        print("2) Remover conta")
        print("3) Buscar conta")
        print("4) Listar contas (in-order)")
        print("5) Transferir (bônus)")
        print("6) Listar histórico de transferências")
        print("7) Visualizar árvore (estrutura)")
        print("8) Validar propriedades RBT")
        print("9) Estatísticas da árvore")
        print("0) Sair")
        op = ler_int("Escolha: ")

        if op == 1:
            n = ler_int("Número da conta: ")
            t = input("Titular: ").strip()
            s = ler_float("Saldo inicial (padrão 0): ")
            banco.criar_conta(n, t, s)
            print("Conta salva com sucesso.")

        elif op == 2:
            n = ler_int("Número da conta a remover: ")
            if banco.remover_conta(n):
                print("Conta removida.")
            else:
                print("Conta não encontrada.")

        elif op == 3:
            n = ler_int("Número da conta: ")
            c = banco.buscar_conta(n)
            if c:
                print(f"Conta {c.numero} | Titular: {c.titular} | Saldo: R$ {c.saldo:.2f}")
            else:
                print("Conta não encontrada.")

        elif op == 4:
            contas = banco.listar_contas()
            if not contas:
                print("Sem contas cadastradas.")
            else:
                print("\n-- CONTAS (ordem crescente do número) --")
                for c in contas:
                    print(f"{c.numero} | {c.titular} | R$ {c.saldo:.2f}")

        elif op == 5:
            o = ler_int("Conta origem: ")
            d = ler_int("Conta destino: ")
            v = ler_float("Valor: ")
            if banco.transferir(o, d, v):
                print("Transferência realizada.")
            else:
                print("Falha na transferência (verifique contas/valor/saldo).")

        elif op == 6:
            hist = banco.listar_historico()
            if not hist:
                print("Sem transferências registradas.")
            else:
                print("\n-- HISTÓRICO (ordenado por data/hora) --")
                for ts, o, d, v in hist:
                    print(f"{ts} | {o} -> {d} | R$ {v:.2f}")

        elif op == 7:
            print("\n-- ESTRUTURA DA ÁRVORE RUBRO-NEGRA --")
            print("🔴 = Vermelho | ⚫ = Preto")
            print(banco.visualizar_arvore())

        elif op == 8:
            print("\n-- VALIDAÇÃO DAS PROPRIEDADES RBT --")
            valida, resultados = banco.validar_rbt()
            for resultado in resultados:
                print(resultado)
            if valida:
                print("\n✅ ÁRVORE É VÁLIDA: Todas as propriedades RBT estão corretas!")
            else:
                print("\n❌ ÁRVORE INVÁLIDA: Existem violações nas propriedades RBT!")

        elif op == 9:
            stats = banco.estatisticas()
            print("\n-- ESTATÍSTICAS DA ÁRVORE --")
            print(f"Total de nós: {stats['total_nos']}")
            print(f"Altura total: {stats['altura_total']}")
            print(f"Altura negra: {stats['altura_negra']}")
            print(f"Nós vermelhos: {stats['nos_vermelhos']}")
            print(f"Nós pretos: {stats['nos_pretos']}")
            if stats['total_nos'] > 0:
                print(f"Proporção vermelho/preto: {stats['nos_vermelhos']}/{stats['nos_pretos']}")

        elif op == 0:
            print("Saindo...")
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    # Execução do menu interativo
    menu()
