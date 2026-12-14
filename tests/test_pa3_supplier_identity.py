"""PA3-only offline checks for supplier names and contract identity."""

import re
import unittest

from src.pa3 import citation_status
from src.pipeline import DATA, rank, sections


class SupplierIdentityTests(unittest.TestCase):
    def test_original_headers_and_sections_agree(self):
        suppliers = {}
        for path in sorted((DATA / "contracts").glob("*.txt")):
            header = path.read_text(encoding="utf-8").splitlines()[0]
            match = re.match(r"CONTRACT ID: (CTR-\d+)\. Supplier: (.+?)\. Service:", header)
            self.assertIsNotNone(match, path.name)
            contract_id, supplier = match.groups()
            self.assertNotIn(contract_id, suppliers)
            suppliers[contract_id] = (supplier, path.name)
        self.assertEqual(len(suppliers), 5)
        self.assertEqual(len({supplier.casefold() for supplier, _ in suppliers.values()}), 5)

        corpus = sections()
        self.assertEqual(len(corpus), 25)
        self.assertEqual(len({row["source_id"] for row in corpus}), 25)
        self.assertEqual({row["contract_id"] for row in corpus}, set(suppliers))
        for row in corpus:
            self.assertEqual((row["supplier"], row["source_file"]), suppliers[row["contract_id"]])
            section_id = row["section"].replace(" ", "_")
            self.assertEqual(row["source_id"], f"{row['contract_id']}::{section_id}")

    def test_duplicate_supplier_retrieval_and_citation_membership(self):
        # Deliberately conflicting fees. Keep the fixture out of the original corpus.
        corpus = [
            {"supplier": "Example Hosting", "contract_id": contract_id,
             "source_id": f"{contract_id}::FEES", "section": "FEES",
             "text": f"The fixed annual fee is EUR {amount}."}
            for contract_id, amount in (("CTR-901", "100"), ("CTR-902", "200"))
        ]
        first, second = [row["source_id"] for row in corpus]
        name_query = "What is the fixed annual fee for Example Hosting?"
        ids = [row["source_id"] for row in rank(name_query, list(reversed(corpus)))]
        self.assertEqual(ids, [first, second])
        id_query = "What is the fixed annual fee for CTR-902?"
        id_query_ids = [row["source_id"] for row in rank(id_query, corpus)]
        self.assertEqual(id_query_ids, [second, first])

        # This amount is true of CTR-901 but does not answer the CTR-902 question.
        wrong_contract = f"The fixed annual fee is EUR 100 [{first}]."
        self.assertEqual(citation_status(wrong_contract, id_query_ids), "VALID")
        self.assertEqual(citation_status(wrong_contract, [second]), "INVALID")
        self.assertEqual(citation_status(f"The fixed annual fee is EUR 200 [{second}].", [second]), "VALID")
        self.assertEqual(citation_status("The fixed annual fee is EUR 200 [Example Hosting].", ids), "INVALID")


if __name__ == "__main__":
    unittest.main()
