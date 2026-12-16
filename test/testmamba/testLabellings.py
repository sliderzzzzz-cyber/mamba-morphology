"""
Test cases for the labelling functions found in the labellings module of 
mamba package.

Python functions and classes:
    partitionLabel
    measureLabelling
    areaLabelling
    diameterLabelling
    feretdiameterLabelling
    volumeLabelling
"""

from mamba import *
import unittest
import random

class TestLabellings(unittest.TestCase):

    def setUp(self):
        # Creating three images for each possible depth
        self.im1_1 = imageMb(1)
        self.im1_2 = imageMb(1)
        self.im1_3 = imageMb(1)
        self.im8_1 = imageMb(8)
        self.im8_2 = imageMb(8)
        self.im8_3 = imageMb(8)
        self.im32_1 = imageMb(32)
        self.im32_2 = imageMb(32)
        self.im32_3 = imageMb(32)
        
    def tearDown(self):
        del(self.im1_1)
        del(self.im1_2)
        del(self.im1_3)
        del(self.im8_1)
        del(self.im8_2)
        del(self.im8_3)
        del(self.im32_1)
        del(self.im32_2)
        del(self.im32_3)

    def testDepthAcceptation(self):
        """Tests that incorrect direction raises an exception"""
        self.assertRaises(MambaError, feretDiameterLabelling, self.im1_1, self.im32_1, "")
        

    def _genTestImage1(self, imOut):
        # Generates test image in imOut
        imOut.reset()
        (w, h) = imOut.getSize()
        # Draws a first rectangle
        drawSquare(imOut, (0, h//8, w - 1, 7*h//8), 20)
        # Draws a point
        imOut.setPixel(40,(w//8, h//2))
        # Draws 3 other squares
        drawSquare(imOut, (23*w//64, 31*h//64, 25*w//64, 33*h//64), 80)
        drawSquare(imOut, (19*w//32, 15*h//32, 21*w//32, 17*h//32), 120)
        drawSquare(imOut, (13*w//16, 7*h//16, 15*w//16, 9*h//16), 160)
    
    def _genTestImage2(self, imOut):
        # Generates test image in imOut with more then 255 labels
        imWrk = imageMb(imOut, 1)
        imWrk.fill(1)
        imWrk.setPixel(0, (0,0))
        computeDistance(imWrk, imOut, HEXAGONAL, FILLED)
        
    def testPartitionLabel(self):
        """Verifies the general partition labelling"""
        self._genTestImage1(self.im8_1)
        nbLabels = partitionLabel(self.im8_1, self.im32_1)
        self.assertEqual(nbLabels, 7, "wrong number of components %d (instead of 7)" % (nbLabels))
        # Tests the binary case
        threshold(self.im8_1, self.im1_1, 20, 20)
        nbLabels = partitionLabel(self.im1_1, self.im32_1)
        self.assertEqual(nbLabels, 7, "wrong number of black and white labelled regions %d (instead of 7)" % (nbLabels))
        # Testing more than 255 regions in image
        self._genTestImage2(self.im32_1)
        nbLabels = partitionLabel(self.im32_1, self.im32_2)
        (x,y) = computeRange(self.im32_1)
        x = y + 1
        self.assertEqual(nbLabels, x, "%d regions , %d labels" % (x,nbLabels))
                     
    def testAreaLabelling(self):
        """Verifies the labelling of each cell with its area"""
        # Testing 8-bit image
        self._genTestImage1(self.im8_1)
        areaLabelling(self.im8_1, self.im32_1)
        for i in [20, 40, 80, 120, 160]:
            threshold(self.im8_1, self.im1_1, i, i)
            vol = computeVolume(self.im1_1)
            threshold(self.im32_1, self.im1_2, vol, vol)
            (x,y) = compare(self.im1_1, self.im1_2, self.im1_3)            
            self.assertLess(x, 0)
        # Testing binary image
        threshold(self.im8_1, self.im1_1, 20, 20)
        negate(self.im1_1, self.im1_1)
        nbLabels = label(self.im1_1, self.im32_2)
        areaLabelling(self.im1_1, self.im32_1)      
        for i in range(1, nbLabels +1):
            threshold(self.im32_2, self.im1_1, i, i)
            vol = computeVolume(self.im1_1)
            threshold(self.im32_1, self.im1_2, vol, vol)
            (x,y) = compare(self.im1_1, self.im1_2, self.im1_3)            
            self.assertLess(x, 0)
            
    def testDiameterLabelling(self):
        """Verifies the labelling of each cell with its diameter"""
        self._genTestImage1(self.im8_1)
        # Grey image
        diameterLabelling(self.im8_1, self.im32_1, 2, HEXAGONAL)
        for i in [20, 40, 80, 120, 160]:
            threshold(self.im8_1, self.im1_1, i, i)
            diam = int(computeDiameter(self.im1_1, 2, grid=HEXAGONAL))
            threshold(self.im32_1, self.im1_2, diam, diam)
            (x,y) = compare(self.im1_1, self.im1_2, self.im1_3)            
            self.assertLess(x, 0)
        # Binary image
        threshold(self.im8_1, self.im1_1, 20, 20)
        diameterLabelling(self.im1_1, self.im32_2, 1, SQUARE)
        threshold(self.im32_2, self.im1_2, 1, 316)
        (x,y) = compare(self.im1_1, self.im1_2, self.im1_3)
        self.assertLess(x, 0)
        
    def testDiameterLabellingGrid(self):
        """Count directional boundary pixels independently of the default grid."""
        even = ((20, 2), (21, 3))
        odd = ((30, 3), (31, 4), (32, 4))
        previous = SQUARE if DEFAULT_GRID == SQUARE else HEXAGONAL
        try:
            for depth, value in ((1, 1), (8, 73), (32, 0x80000049)):
                source = imageMb(64, 8, depth)
                output = imageMb(source, 32)
                for point in even + odd:
                    source.setPixel(value, point)
                if depth != 1:
                    # An adjacent cell of a different value remains separate.
                    source.setPixel(9, (33, 4))
                for default in (HEXAGONAL, SQUARE):
                    setDefaultGrid(default)
                    for explicit in (HEXAGONAL, SQUARE, None):
                        self._checkDirections(source, output, even, odd, default, explicit)
        finally:
            setDefaultGrid(previous)

    def _checkDirections(self, source, output, even, odd, default, explicit):
        depth = source.getDepth()
        # Counts in directions 1..4 (square) or 1..3 (hexagonal).
        # Subtract one pixel per same-value link along the chosen direction.
        # Both diagonals are square links in direction 4. Only the odd-row
        # diagonal is a hexagonal link (direction 3). The last link is east.
        square = ((even, (2, 2, 2, 1)), (odd, (3, 3, 2, 2)))
        hexagonal = ((even[:1], (1, 1, 1)), (even[1:], (1, 1, 1)),
                     (odd, (3, 2, 2)))
        grid = default if explicit is None else explicit
        cells = square if grid == SQUARE else hexagonal
        axes = 4 if grid == SQUARE else 3
        for direction in range(1, 2 * axes + 1):
            with self.subTest(depth=depth, default=default,
                              explicit=explicit, direction=direction):
                # Opposite directions use the same axis.
                axis = (direction - 1) % axes
                expected = {p: counts[axis] for points, counts in cells
                            for p in points}
                if depth != 1:
                    expected[33, 4] = 1
                if explicit is None:
                    diameterLabelling(source, output, direction)
                else:
                    diameterLabelling(source, output, direction, grid=explicit)
                self.assertEqual(DEFAULT_GRID, default)
                self._checkMap(output, expected)

    def _checkMap(self, output, expected):
        width, height = output.getSize()
        for y in range(height):
            for x in range(width):
                point = (x, y)
                self.assertEqual(output.getPixel(point), expected.get(point, 0), point)

    def testPartitionBackgroundGrid(self):
        """Zero cells need their own connectivity even when diameters hide it."""
        source = imageMb(64, 8, 8)
        source.fill(7)
        holes = ((20, 2), (21, 3))
        for point in holes:
            source.setPixel(0, point)
        mask = imageMb(source, 1)
        mask.fill(1)
        output = imageMb(source, 32)
        previous = SQUARE if DEFAULT_GRID == SQUARE else HEXAGONAL
        try:
            for default in (HEXAGONAL, SQUARE):
                setDefaultGrid(default)
                for grid in (HEXAGONAL, SQUARE):
                    with self.subTest(default=default, grid=grid):
                        size = 2 if grid == SQUARE else 1
                        measureLabelling(source, mask, output, grid=grid)
                        self.assertEqual([output.getPixel(p) for p in holes], [size, size])
                # Old positional calls still follow the current default.
                size = 2 if default == SQUARE else 1
                self.assertEqual(partitionLabel(source, output), 2 if size == 2 else 3)
                for operation, args in ((measureLabelling, (source, mask, output)),
                                        (areaLabelling, (source, output))):
                    operation(*args)
                    self.assertEqual([output.getPixel(p) for p in holes], [size, size])
                    self.assertEqual(output.getPixel((0, 0)), 64 * 8 - 2)
        finally:
            setDefaultGrid(previous)

    def testFeretBinaryGrid(self):
        """Only foreground particles get a Feret diameter on a binary image."""
        self._checkFeretGrid(1, 0, 1)

    def testFeretPartitionGrid(self):
        """Disconnected cells with the same value, including zero, stay distinct."""
        for depth, value in ((8, 73), (32, 0x80000049)):
            self._checkFeretGrid(depth, 0, value)
            self._checkFeretGrid(depth, value, 0)

    def _checkFeretGrid(self, depth, background, value):
        source = imageMb(64, 8, depth)
        source.fill(background)
        output = imageMb(source, 32)
        point = (0, 0)
        box = [(x, y) for x in range(60, 64) for y in range(5, 8)]
        # Down-right from an even row and down-left from an odd row.
        # Each pair splits into two singletons on the hexagonal grid.
        split = [(10, 2), (11, 3), (20, 3), (19, 4)]
        # The opposite diagonals are neighbors on both grids.
        joined = [(30, 2), (29, 3), (40, 3), (41, 4)]
        for p in [point] + box + split + joined:
            source.setPixel(value, p)
        if depth != 1:
            # Touching the rectangle, with a different value.
            source.setPixel(73 if depth == 32 else 9, (59, 6))

        previous = SQUARE if DEFAULT_GRID == SQUARE else HEXAGONAL
        try:
            for grid in (HEXAGONAL, SQUARE):
                setDefaultGrid(grid)
                for axis, direction in enumerate(("horizontal", "vertical")):
                    with self.subTest(depth=depth, value=value, grid=grid, axis=direction):
                        # The outer partition cell spans the full image.
                        expected = {}
                        if depth != 1:
                            span = source.getSize()[axis]
                            expected = {(x, y): span for y in range(8) for x in range(64)}
                            expected[59, 6] = 1
                        expected[point] = 1
                        expected.update(dict.fromkeys(box, (4, 3)[axis]))
                        expected.update(dict.fromkeys(split, 1 if grid == HEXAGONAL else 2))
                        expected.update(dict.fromkeys(joined, 2))
                        feretDiameterLabelling(source, output, direction)
                        self.assertEqual(DEFAULT_GRID, grid)
                        self._checkMap(output, expected)
        finally:
            setDefaultGrid(previous)

    def testFeretDiameterLabelling(self):
        """ Verifies the labelling of each cell with its Feret diameter"""
        self._genTestImage1(self.im8_1)
        # Binary case
        threshold(self.im8_1, self.im1_1, 20, 20)
        negate(self.im1_1, self.im1_1)
        feretDiameterLabelling(self.im1_1, self.im32_1, "horizontal")
        resList = [256, 1, 9, 17, 33]
        j = 0
        for i in [0, 40, 80, 120, 160]:
            threshold(self.im8_1, self.im1_2, i, i)
            threshold(self.im32_1, self.im1_1, resList[j], resList[j])
            (x,y) = compare(self.im1_1, self.im1_2, self.im1_3)            
            self.assertLess(x, 0)
            j = j + 1
        # 8-bit case
        feretDiameterLabelling(self.im8_1, self.im32_1, "vertical")
        threshold(self.im8_1, self.im1_1, 20, 20)
        threshold(self.im32_1, self.im1_2, 193, 193)
        (x,y) = compare(self.im1_1, self.im1_2, self.im1_3)
        self.assertLess(x, 0)
        # 32-bit case
        self._genTestImage2(self.im32_1)
        feretDiameterLabelling(self.im32_1, self.im32_2, "vertical")
        (x,y) = computeRange(self.im32_2)
        self.assertEqual(y, 256, "Feret diameter : %d" % (y))
   
    def testVolumeLabelling(self):
        """Testing the volume labelling"""
        self._genTestImage1(self.im8_1)
        # 8-bit mask
        volumeLabelling(self.im8_1, self.im8_1, self.im32_1)
        for i in [0, 40, 80, 120, 160]:
            threshold(self.im8_1, self.im1_1, i, i)
            v = computeVolume(self.im1_1)
            s = v * i
            threshold(self.im32_1, self.im1_2, s, s)
            (x,y) = compare(self.im1_1, self.im1_2, self.im1_3)            
            self.assertLess(x, 0) 
        # 32-bit mask (previous one multiplied by itself)
        mul(self.im8_1, self.im8_1, self.im32_2)
        volumeLabelling(self.im8_1, self.im32_2, self.im32_1)
        for i in [0, 40, 80, 120, 160]:
            threshold(self.im8_1, self.im1_1, i, i)
            v = computeVolume(self.im1_1)
            s = v * i * i
            threshold(self.im32_1, self.im1_2, s, s)
            (x,y) = compare(self.im1_1, self.im1_2, self.im1_3)            
            self.assertLess(x, 0) 

        
        
        
        



    
