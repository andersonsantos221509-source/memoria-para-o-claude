"""Testes rápidos da lógica de menções, teto e flags de DM (sem conectar ao Discord)."""

import os
import unittest

import bot


class TestDmSeguro(unittest.TestCase):
    def test_dm_desligado_por_padrao(self):
        antigo = os.environ.pop("DM_ATIVO", None)
        try:
            self.assertFalse(bot.ler_dm_ativo(None))
        finally:
            if antigo is not None:
                os.environ["DM_ATIVO"] = antigo
        self.assertFalse(bot.ler_dm_ativo("0"))
        self.assertFalse(bot.ler_dm_ativo(""))
        self.assertFalse(bot.ler_dm_ativo("true"))
        self.assertTrue(bot.ler_dm_ativo("1"))

    def test_teto_padrao_e_maximo_absoluto(self):
        antigo = os.environ.pop("DM_TETO", None)
        try:
            self.assertEqual(bot.normalizar_teto(None), 5)
        finally:
            if antigo is not None:
                os.environ["DM_TETO"] = antigo
        self.assertEqual(bot.normalizar_teto("5"), 5)
        self.assertEqual(bot.normalizar_teto("20"), 20)
        self.assertEqual(bot.normalizar_teto("99"), 20)
        self.assertEqual(bot.normalizar_teto("0"), 1)
        self.assertEqual(bot.normalizar_teto("abc"), 5)

    def test_extrai_mencoes_explicitas_e_remove_duplicatas(self):
        texto = "envie para <@111> <@!222> <@111> e ignore 333 e @nome"
        self.assertEqual(bot.extrair_ids_mencoes(texto), [111, 222])

    def test_texto_sem_mencao_nao_varre_ids_soltos(self):
        self.assertEqual(bot.extrair_ids_mencoes("123456789012345678"), [])
        self.assertEqual(bot.extrair_ids_mencoes(""), [])

    def test_cap_usa_minimo_entre_limite_e_teto(self):
        ids = [1, 2, 3, 4, 5, 6, 7]
        self.assertEqual(bot.limitar_destinatarios(ids, limite=1, teto=5), [1])
        self.assertEqual(bot.limitar_destinatarios(ids, limite=10, teto=5), [1, 2, 3, 4, 5])
        self.assertEqual(bot.limitar_destinatarios(ids, limite=20, teto=20), ids)
        self.assertEqual(bot.limitar_destinatarios(ids, limite=20, teto=99), ids)

    def test_boot_le_ambiente_e_dm_comeca_desligado(self):
        antigo_ativo = os.environ.get("DM_ATIVO")
        antigo_teto = os.environ.get("DM_TETO")
        try:
            os.environ.pop("DM_ATIVO", None)
            os.environ.pop("DM_TETO", None)
            cfg = bot.ConfigDM()
            self.assertFalse(cfg.ativo)
            self.assertEqual(cfg.teto, 5)

            os.environ["DM_ATIVO"] = "1"
            os.environ["DM_TETO"] = "50"
            cfg.recarregar_do_ambiente()
            self.assertTrue(cfg.ativo)
            self.assertEqual(cfg.teto, 20)
        finally:
            if antigo_ativo is None:
                os.environ.pop("DM_ATIVO", None)
            else:
                os.environ["DM_ATIVO"] = antigo_ativo
            if antigo_teto is None:
                os.environ.pop("DM_TETO", None)
            else:
                os.environ["DM_TETO"] = antigo_teto

    def test_intents_privilegiados_desligados(self):
        self.assertFalse(bot.intents.message_content)
        self.assertFalse(bot.intents.members)
        self.assertTrue(bot.intents.guilds)

    def test_comandos_existentes_permanecem(self):
        nomes = {cmd.name for cmd in bot.bot.tree.get_commands()}
        for esperado in (
            "banir",
            "expulsar",
            "silenciar",
            "criar_canal",
            "criar_categoria",
            "criar_cargo",
            "dar_cargo",
            "status",
            "dm",
            "dm_config",
        ):
            self.assertIn(esperado, nomes)


if __name__ == "__main__":
    unittest.main()
