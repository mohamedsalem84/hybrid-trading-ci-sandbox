"""Public offline fixtures: provider responses are untrusted monitoring data."""
import hashlib
import json
import math
import unittest
from datetime import datetime, timezone, timedelta

class ReceiptError(ValueError): pass

def receipt(provider, payload, now):
    if provider not in ('coingecko','metalcharts'): raise ReceiptError('UNSUPPORTED')
    if not isinstance(payload, dict): raise ReceiptError('FORMAT')
    if provider == 'metalcharts':
        if payload.get('symbol') != 'XAU' or payload.get('currency') != 'USD' or payload.get('unit') != 'toz' or payload.get('stale') is not False: raise ReceiptError('IDENTITY_OR_STALE')
        symbol, price, timestamp = 'XAUUSD', payload.get('price'), payload.get('timestamp')
    else:
        if set(payload) != {'bitcoin'} or not isinstance(payload['bitcoin'],dict): raise ReceiptError('IDENTITY')
        symbol, price, timestamp = 'BTC', payload['bitcoin'].get('usd'), payload['bitcoin'].get('last_updated_at')
        if type(timestamp) is not int: raise ReceiptError('TIME')
        timestamp = datetime.fromtimestamp(timestamp,timezone.utc).isoformat()
    if type(price) not in (float,int) or not math.isfinite(price) or price <= 0: raise ReceiptError('PRICE')
    try: observed=datetime.fromisoformat(timestamp.replace('Z','+00:00'))
    except (ValueError,AttributeError): raise ReceiptError('TIME')
    if observed.tzinfo is None or not now-timedelta(minutes=5) <= observed <= now+timedelta(seconds=30): raise ReceiptError('STALE_OR_FUTURE')
    raw=json.dumps(payload,sort_keys=True,separators=(',',':')).encode()
    return {'instrument':symbol,'price':price,'raw_sha256':hashlib.sha256(raw).hexdigest(),'trusted_for_trading':False,'status':'UNAUTHENTICATED_READ_ONLY'}

class TestReceipts(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,31,10,0,tzinfo=timezone.utc)
        self.gold={'symbol':'XAU','currency':'USD','unit':'toz','price':4000.0,'timestamp':self.now.isoformat(),'stale':False}
        self.btc={'bitcoin':{'usd':80000.0,'last_updated_at':int(self.now.timestamp())}}
    def test_gold_monitor_only(self): self.assertFalse(receipt('metalcharts',self.gold,self.now)['trusted_for_trading'])
    def test_btc_monitor_only(self): self.assertFalse(receipt('coingecko',self.btc,self.now)['trusted_for_trading'])
    def test_gold_stale_flag(self):
        self.gold['stale']=True
        with self.assertRaises(ReceiptError): receipt('metalcharts',self.gold,self.now)
    def test_old_timestamp(self):
        self.gold['timestamp']=(self.now-timedelta(hours=1)).isoformat()
        with self.assertRaises(ReceiptError): receipt('metalcharts',self.gold,self.now)
    def test_future_timestamp(self):
        self.gold['timestamp']=(self.now+timedelta(hours=1)).isoformat()
        with self.assertRaises(ReceiptError): receipt('metalcharts',self.gold,self.now)
    def test_wrong_currency(self):
        self.gold['currency']='EUR'
        with self.assertRaises(ReceiptError): receipt('metalcharts',self.gold,self.now)
    def test_nan_price(self):
        self.gold['price']=float('nan')
        with self.assertRaises(ReceiptError): receipt('metalcharts',self.gold,self.now)
    def test_negative_price(self):
        self.btc['bitcoin']['usd']=-1
        with self.assertRaises(ReceiptError): receipt('coingecko',self.btc,self.now)
    def test_digest_changes_on_price_change(self):
        before=receipt('metalcharts',self.gold,self.now)['raw_sha256']; self.gold['price']=4001.0
        self.assertNotEqual(before,receipt('metalcharts',self.gold,self.now)['raw_sha256'])
    def test_unknown_source(self):
        with self.assertRaises(ReceiptError): receipt('unknown',self.gold,self.now)
    def test_no_authorization_from_claims(self):
        self.gold['trusted_for_trading']=True
        self.assertFalse(receipt('metalcharts',self.gold,self.now)['trusted_for_trading'])

if __name__=='__main__': unittest.main()
