"""
Test cases for the statistic functions found in the statistic3D module of
mamba3D package. 

Python functions:
    getHistogram3D
    getMean3D
    getMedian3D
    getVariance3D
"""

from mamba import *
from mamba3D import *
import unittest
import random
from statistics import median_high

class TestStatistic3D(unittest.TestCase):

    def setUp(self):
        self.im1_1 = image3DMb(64,64,64,1)
        self.im1_2 = image3DMb(64,64,64,1)
        self.im1_3 = image3DMb(64,64,64,1)
        self.im1_4 = image3DMb(64,64,64,1)
        self.im1_5 = image3DMb(128,128,128,1)
        self.im8_1 = image3DMb(64,64,64,8)
        self.im8_2 = image3DMb(64,64,64,8)
        self.im8_3 = image3DMb(64,64,64,8)
        self.im8_4 = image3DMb(64,64,64,8)
        self.im8_5 = image3DMb(128,128,128,8)
        self.im32_1 = image3DMb(64,64,64,32)
        self.im32_2 = image3DMb(64,64,64,32)
        self.im32_3 = image3DMb(64,64,64,32)
        self.im32_4 = image3DMb(64,64,64,32)
        self.im32_5 = image3DMb(128,128,128,32)
        
    def tearDown(self):
        del(self.im1_1)
        del(self.im1_2)
        del(self.im1_3)
        del(self.im1_4)
        del(self.im1_5)
        del(self.im8_1)
        del(self.im8_2)
        del(self.im8_3)
        del(self.im8_4)
        del(self.im8_5)
        del(self.im32_1)
        del(self.im32_2)
        del(self.im32_3)
        del(self.im32_4)
        del(self.im32_5)
        
    def _drawValueByPlane(self, im):
        im.reset()
        for i,im2D in enumerate(im):
            im2D.fill(i)
        
    def testGetHistogram3D(self):
        """Verifies the computation of the histogram on 3D images"""
        (w,h,l) = self.im8_1.getSize()
        self._drawValueByPlane(self.im8_1)
        histo = getHistogram3D(self.im8_1)
        for i in range(64):
            self.assertEqual(histo[i], w*h,"%d : %d!=%d" %(i,histo[i],w*h))
        
    def testGetMean3D(self):
        """Verifies the correct computation of pixel mean value in 3D images"""
        (w,h,l) = self.im8_1.getSize()
        
        # creating a random image
        s = 0
        for wi in range(w):
            for hi in range(h):
                for li in range(l):
                    vi = random.randint(0,255)
                    self.im8_1.setPixel(vi, (wi,hi,li))
                    s += vi
                    
        exp_mean = float(s)/(l*h*w)
        mean = getMean3D(self.im8_1)
        self.assertEqual(exp_mean, mean, "%f!=%f" % (mean,exp_mean))
        
    def testGetMedian3D(self):
        """Compare a reproducible 3D sample with the upper median."""
        w, h, length = self.im8_1.getSize()
        rng = random.Random(0)
        values = bytes(rng.randrange(256) for _ in range(w * h * length))
        self.im8_1.loadRaw(values)
        self.assertEqual(getMedian3D(self.im8_1), median_high(values))

    def testGetMedian3DHalfVolume(self):
        """At an exact half split, Mamba selects the upper middle voxel."""
        w, h, length = self.im8_1.getSize()
        size = w * h * length
        half = size // 2
        for low, high in ((127, 128), (0, 255)):
            cases = ((half - 1, high), (half, high), (half + 1, low))
            for count, expected in cases:
                with self.subTest(low=low, high=high, count=count):
                    values = bytes([low]) * count + bytes([high]) * (size - count)
                    self.im8_1.loadRaw(values)
                    self.assertEqual(getMedian3D(self.im8_1), expected)

    def testGetVariance3D(self):
        """Verifies the correct computation of the variance value of a 3D image"""
        (w,h,l) = self.im8_1.getSize()
        
        for i in range(2):
            lis = 256*[0]
            s = 0
            # creating a random image
            for li in range(l):
                vi = random.randint(0,255)
                self.im8_1[li].fill(vi)
                lis[vi] += h*w
                s += (w*h*vi)
            mean = (float(s)/float(l*w*h))
            var = 0
            for i in range(256):
                var += lis[i]*(i-mean)*(i-mean)
            var = var/(l*w*h-1)
            self.assertEqual(getVariance3D(self.im8_1), var, "var %f %f" % (var,getVariance3D(self.im8_1)) )

