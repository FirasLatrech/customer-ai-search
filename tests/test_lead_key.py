import os
import unittest

from _cas import CasCase
import lead_key


class MakeKey(unittest.TestCase):
    def test_domain_wins_and_is_normalised(self):
        self.assertEqual(lead_key.make_key("Acme Inc", "https://www.Acme.com/about"), "acme.com")
        self.assertEqual(lead_key.make_key("Acme", "careers.acme.com"), "acme.com")
        self.assertEqual(lead_key.make_key("Acme", "http://acme.com:8080/x"), "acme.com")

    def test_two_level_suffix(self):
        self.assertEqual(lead_key.make_key("A", "https://shop.acme.co.uk"), "acme.co.uk")

    def test_aggregator_hosts_fall_back_to_name(self):
        for host in ("https://www.linkedin.com/company/acme", "crunchbase.com/organization/acme",
                     "facebook.com/acme", "instagram.com/acme", "https://x.com/acme", "twitter.com/acme",
                     "youtube.com/@acme", "medium.com/@acme", "github.com/acme", "acme.notion.site",
                     "sites.google.com/acme", "apps.apple.com/app/acme"):
            self.assertEqual(lead_key.make_key("Acme Inc", host), "name:acme-inc", host)

    def test_shared_suffixes_keep_full_host(self):
        for host in ("github.io", "myshopify.com", "wixsite.com", "webflow.io", "vercel.app", "netlify.app",
                     "herokuapp.com", "blogspot.com", "wordpress.com", "substack.com"):
            self.assertEqual(lead_key.make_key("A", f"https://www.acme.{host}/x"), f"acme.{host}", host)
            self.assertEqual(lead_key.make_key("A", f"https://beta.{host}"), f"beta.{host}", host)

    def test_unicode_host_is_idna_encoded(self):
        self.assertEqual(lead_key.make_key("B", "https://bücher.de/x"), "xn--bcher-kva.de")
        self.assertTrue(lead_key.is_valid_key(lead_key.make_key("B", "https://bücher.de")))
        self.assertEqual(lead_key.make_key("B", "http://a..b/"), "name:b")

    def test_ip_hosts_fall_back_to_name(self):
        for host in ("http://192.168.1.5/x", "10.0.0.1", "http://[::1]:8080/"):
            self.assertEqual(lead_key.make_key("Acme", host), "name:acme", host)

    def test_name_fallback(self):
        self.assertEqual(lead_key.make_key("Acme, Inc. & Sons"), "name:acme-inc-sons")
        self.assertEqual(lead_key.make_key("Zoë Café", "not a url"), "name:zoe-cafe")

    def test_long_name_is_truncated_with_hash(self):
        key = lead_key.make_key("x" * 100)
        slug, suffix = key[len("name:"):].rsplit("-", 1)
        self.assertEqual(len(slug), 60)
        self.assertEqual(len(suffix), 8)
        self.assertEqual(key, lead_key.make_key("x" * 100))
        self.assertNotEqual(key, lead_key.make_key("x" * 100 + "y"))

    def test_non_latin_name_still_gets_a_key(self):
        key = lead_key.make_key("Пример")
        self.assertTrue(lead_key.is_valid_key(key))

    def test_nothing_to_key_on(self):
        with self.assertRaises(ValueError):
            lead_key.make_key("  ", "")

    def test_folder_name(self):
        self.assertEqual(lead_key.folder_name("name:acme-inc"), "acme-inc")
        self.assertEqual(lead_key.folder_name("acme.com"), "acme.com")
        self.assertEqual(lead_key.folder_name("a_b/c"), "a-b-c")

    def test_is_valid_key(self):
        for good in ("acme.com", "acme.co.uk", "name:acme-inc"):
            self.assertTrue(lead_key.is_valid_key(good), good)
        for bad in ("Acme.com", "acme", "name:Acme", "a/b.com", "", "acme.com/x"):
            self.assertFalse(lead_key.is_valid_key(bad), bad)


class Dnc(CasCase):
    def test_keys_and_company_slugs(self):
        self.write_pipeline(
            {"company": "Acme Inc.", "key": "acme.com", "status": "do_not_contact"},
            {"company": "Open Co", "key": "open.com", "status": "contacted"},
        )
        os.environ["CAS_ROOT"] = str(self.root)
        self.addCleanup(os.environ.pop, "CAS_ROOT")
        dnc = lead_key.dnc_keys_and_slugs()
        self.assertEqual(dnc, ({"acme.com"}, {"acme-inc"}))
        self.assertTrue(lead_key.is_dnc("other.com", "ACME Inc", dnc))
        self.assertTrue(lead_key.is_dnc("acme.com", "Whatever", dnc))
        self.assertFalse(lead_key.is_dnc("open.com", "Open Co", dnc))
        self.assertFalse(lead_key.is_dnc("x.com", "", dnc))


class Cli(CasCase):
    def test_company_and_website(self):
        r = self.run_tool("lead_key.py", "--company", "Acme Inc", "--website", "https://www.acme.com/about")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "acme.com"))

    def test_company_only(self):
        r = self.run_tool("lead_key.py", "--company", "Acme Inc")
        self.assertEqual(r.stdout.strip(), "name:acme-inc")

    def test_missing_input_exits_1(self):
        self.assertEqual(self.run_tool("lead_key.py").returncode, 1)

    def test_audit_missing_file_is_clean(self):
        r = self.run_tool("lead_key.py", "--audit")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_audit_flags_malformed_and_duplicates(self):
        self.write_seen({
            "acme.com": {"company": "Acme", "website": "https://acme.com"},
            "www.acme.com": {"company": "Acme", "website": "https://acme.com"},
            "Bad Key": {"company": "Bad Key"},
        })
        r = self.run_tool("lead_key.py", "--audit")
        self.assertEqual(r.returncode, 1)
        self.assertIn("malformed key: 'Bad Key'", r.stdout)
        self.assertIn("duplicate lead 'acme.com'", r.stdout)

    def test_audit_clean(self):
        self.write_seen({"acme.com": {"company": "Acme", "website": "https://acme.com"}})
        r = self.run_tool("lead_key.py", "--audit")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_audit_corrupt_file_exits_1(self):
        self.write("prospects/seen_leads.json", "{nope")
        self.assertEqual(self.run_tool("lead_key.py", "--audit").returncode, 1)


if __name__ == "__main__":
    unittest.main()
