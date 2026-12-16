import unittest

from src.reference_node import DidDocument, ReferenceNode, cid_for


class ReferenceNodeTests(unittest.TestCase):
    def setUp(self):
        self.node = ReferenceNode()
        self.holder = DidDocument("did:phi:holder-001", "did:phi:holder-001#keys-1", "https://example.invalid")
        self.node.register_did(self.holder)
        self.credential = {
            "credentialSubject": {"id": self.holder.did, "tier": "community"},
            "proof": {"jws": "simulated-proof"},
        }

    def test_cid_is_stable_across_key_order(self):
        self.assertEqual(cid_for({"a": 1, "b": 2}), cid_for({"b": 2, "a": 1}))

    def test_content_round_trip_and_receipt(self):
        cid = self.node.put_json(self.credential)
        self.assertEqual(self.node.get_json(cid), self.credential)
        receipt = self.node.record_storage_receipt("provider-001", cid)
        self.assertEqual(receipt.cid, cid)
        self.assertGreater(receipt.size_bytes, 0)

    def test_valid_presentation(self):
        cid = self.node.put_json(self.credential)
        self.assertTrue(self.node.verify_presentation(self.holder.did, cid))

    def test_wrong_subject_is_rejected(self):
        credential = {**self.credential, "credentialSubject": {"id": "did:phi:other"}}
        cid = self.node.put_json(credential)
        self.assertFalse(self.node.verify_presentation(self.holder.did, cid))

    def test_unknown_did_and_content_fail(self):
        with self.assertRaises(LookupError):
            self.node.resolve_did("did:phi:missing")
        with self.assertRaises(LookupError):
            self.node.get_json("bafybeimissing")


if __name__ == "__main__":
    unittest.main()
