"""Testes das hipóteses, dos casos de controle e da integridade do relatório."""

import unittest
from analisar import PASTA, Evento, classificar, comparar, ler_eventos, relatorio


def evento(t, tipo, recurso="x", pc="PC", processo="P"):
    return Evento(t, pc, processo, tipo, recurso)


class Triagem(unittest.TestCase):
    def setUp(self):
        self.docs = [evento(i, "alteracao", str(i)) for i in range(5)]
        self.entrada = evento(0, "permissao_entrada")
        self.gravacao = evento(10, "gravacao_local")
        self.saida = evento(15, "saida_bloqueada")

    def test_quatro_casos(self):
        self.assertEqual(classificar(ler_eventos()), {
            ("PC-01", "P01", "arquivos"): ("Alta", 21),
            ("PC-02", "P02", "arquivos"): ("Revisar", 76),
            ("PC-03", "P03", "entrada"): ("Alta", 152),
            ("PC-04", "P04", "entrada"): ("Revisar", 180),
        })

    def test_documentos_distintos(self):
        repetidos = [evento(i, "alteracao") for i in range(10)]
        self.assertFalse(classificar(repetidos + [evento(11, "aviso_resgate")]))

    def test_limites_da_janela(self):
        for t, nivel in [(60, "Alta"), (61, "Revisar")]:
            with self.subTest(t=t):
                casos = classificar(self.docs + [evento(t, "aviso_resgate")])
                self.assertEqual(casos["PC", "P", "arquivos"][0], nivel)

    def test_processos_separados(self):
        outro = self.saida._replace(processo="outro")
        self.assertEqual(classificar([self.entrada, self.gravacao, outro]),
                         {("PC", "P", "entrada"): ("Revisar", 0)})

    def test_estacoes_separadas(self):
        casos = classificar(self.docs + [evento(10, "aviso_resgate", pc="outra")])
        self.assertEqual(casos["PC", "P", "arquivos"][0], "Revisar")

    def test_sem_gravacao(self):
        self.assertEqual(classificar([self.entrada, self.saida]),
                         classificar([self.entrada]))

    def test_ordem_temporal(self):
        casos = classificar([self.saida, self.gravacao, self.entrada])
        self.assertEqual(casos["PC", "P", "entrada"], ("Alta", 15))
        fora_de_ordem = [self.entrada, self.saida, self.gravacao._replace(segundo=20)]
        self.assertEqual(classificar(fora_de_ordem), classificar([self.entrada]))

    def test_permissao_expirada(self):
        casos = classificar([self.entrada, self.gravacao, self.saida._replace(segundo=61)])
        self.assertEqual(casos["PC", "P", "entrada"], ("Revisar", 0))

    def test_copia_com_divergencias(self):
        self.assertEqual(comparar({"a": "1", "b": "2"}, {"a": "0", "c": "3"}),
                         (["b"], ["a"], ["c"]))

    def test_copia_fiel(self):
        self.assertEqual(comparar({"a": "1"}, {"a": "1"}), ([], [], []))

    def test_relatorio_publicado(self):
        self.assertEqual(relatorio() + "\n", (PASTA / "resultados.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
