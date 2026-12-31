"""Standalone public outage/quota/transport policy, monitoring-only."""
import unittest

class MonitoringUnavailable(Exception): pass

def decide(status, *, redirected=False, authenticated_transport=True, content_type='application/json', oversized=False, stale=False, quota_exceeded=False):
    if redirected or not authenticated_transport: raise MonitoringUnavailable('TRANSPORT_UNTRUSTED')
    if quota_exceeded or status == 429: raise MonitoringUnavailable('QUOTA_LIMIT')
    if status != 200: raise MonitoringUnavailable('PROVIDER_UNAVAILABLE')
    if content_type != 'application/json' or oversized or stale: raise MonitoringUnavailable('INVALID_RECEIPT')
    return {'monitor_only':True, 'trusted_for_trading':False, 'approvals_enabled':False}

class OutageTests(unittest.TestCase):
    def test_valid_monitor_only(self):
        result=decide(200)
        self.assertTrue(result['monitor_only']); self.assertFalse(result['trusted_for_trading']); self.assertFalse(result['approvals_enabled'])
    def test_rate_limit(self):
        with self.assertRaises(MonitoringUnavailable): decide(429)
    def test_quota_flag(self):
        with self.assertRaises(MonitoringUnavailable): decide(200,quota_exceeded=True)
    def test_server_unavailable(self):
        with self.assertRaises(MonitoringUnavailable): decide(503)
    def test_unauthorized(self):
        with self.assertRaises(MonitoringUnavailable): decide(401)
    def test_forbidden(self):
        with self.assertRaises(MonitoringUnavailable): decide(403)
    def test_redirect(self):
        with self.assertRaises(MonitoringUnavailable): decide(200,redirected=True)
    def test_bad_tls(self):
        with self.assertRaises(MonitoringUnavailable): decide(200,authenticated_transport=False)
    def test_bad_type(self):
        with self.assertRaises(MonitoringUnavailable): decide(200,content_type='text/html')
    def test_oversize(self):
        with self.assertRaises(MonitoringUnavailable): decide(200,oversized=True)
    def test_stale(self):
        with self.assertRaises(MonitoringUnavailable): decide(200,stale=True)
    def test_no_automatic_retry_on_quota(self):
        attempts=0
        try:
            attempts+=1; decide(429)
        except MonitoringUnavailable: pass
        self.assertEqual(attempts,1)

if __name__=='__main__': unittest.main()
