import unittest
from speedbreaker_alert import SpeedbreakerAlert, speedbreaker_classes, MESSAGE

class SpeedbreakerTests(unittest.TestCase):
    def test_class_filter_excludes_potholes_and_cracks(self):
        self.assertEqual(speedbreaker_classes({0:'pothole',1:'Speed-Bump',2:'speed_breaker',3:'crack'}),[1,2])

    def test_consensus_cooldown_and_missing_current_detection(self):
        alert=SpeedbreakerAlert(frames=5,hits=3,cooldown=5)
        self.assertFalse(alert.update(True,0))
        self.assertFalse(alert.update(False,1))
        self.assertFalse(alert.update(True,2))
        self.assertTrue(alert.update(True,3))
        self.assertFalse(alert.update(True,4))
        self.assertFalse(alert.update(False,8))
        self.assertTrue(alert.update(True,9))
        self.assertEqual(MESSAGE,'Alert: speed breaker ahead')

if __name__=='__main__':unittest.main()
