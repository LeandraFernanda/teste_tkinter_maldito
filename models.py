# models.py
class OrdemServico:
    """Representa uma ordem de serviço da assistência técnica."""

    SITUACOES_VALIDAS = ["Pendente", "Em andamento", "Concluído", "Entregue"]

    def __init__(self, numero, cliente, telefone, equipamento,
                 marca_modelo, descricao, valor, situacao="Pendente"):
        self.numero = numero
        self.cliente = cliente
        self.telefone = telefone
        self.equipamento = equipamento
        self.marca_modelo = marca_modelo
        self.descricao = descricao
        self.valor = valor
        self.situacao = situacao

    def alterar_situacao(self, nova_situacao):
        """Atualiza a situação da OS, validando o valor informado."""
        if nova_situacao not in self.SITUACOES_VALIDAS:
            raise ValueError(f"Situação inválida: {nova_situacao}")
        self.situacao = nova_situacao

    def exibir_informacoes(self):
        """Retorna um dicionário com os dados da OS para exibição."""
        return {
            "numero": self.numero,
            "cliente": self.cliente,
            "telefone": self.telefone,
            "equipamento": self.equipamento,
            "marca_modelo": self.marca_modelo,
            "descricao": self.descricao,
            "valor": self.valor,
            "situacao": self.situacao,
        }

    def __str__(self):
        return (f"OS {self.numero:03d} | {self.cliente} | "
                f"{self.equipamento} | {self.situacao} | R$ {self.valor:.2f}")
                
