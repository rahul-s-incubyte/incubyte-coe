# -*- coding: utf-8 -*-
import unittest

from gilded_rose import Item, GildedRose


class GildedRoseTest(unittest.TestCase):
    
    def test_normal_item_before_expiry(self):
        # Arrange
        item = Item("Normal Item",10, 20)
        gilded_rose = GildedRose([item])

        # Act
        gilded_rose.update_quality()

        #Assert
        self.assertEqual(9,item.sell_in)
        self.assertEqual(19,item.quality)

    def test_normal_item_with_zero_quality(self):
        #Arrange
        item = Item("Normal Item", 5, 0)
        gilded_rose = GildedRose([item])

        #Act
        gilded_rose.update_quality()

        #Assert
        self.assertEqual(4, item.sell_in)
        self.assertEqual(0, item.quality)

    def test_expired_item_quality_cannot_be_negative(self):
        #Arrange
        item = Item("Normal Item", -2, 1)
        gilded_rose = GildedRose([item])

        # Act
        gilded_rose.update_quality()

        #Assert
        self.assertEqual(-3, item.sell_in)
        self.assertEqual(0, item.quality)

    def test_sulfrus_remains_unchanged(self):
        # Arrange
        item = Item("Sulfuras, Hand of Ragnaros", 10, 80)
        gilded_rose = GildedRose([item])

        # Act
        gilded_rose.update_quality()

        #Assert
        self.assertEqual(10,item.sell_in)
        self.assertEqual(80,item.quality)

    def test_expired_sulfrus_remains_unchanged(self):
            # Arrange
            item = Item("Sulfuras, Hand of Ragnaros", -5, 80)
            gilded_rose = GildedRose([item])
    
            # Act
            gilded_rose.update_quality()
    
            #Assert
            self.assertEqual(-5,item.sell_in)
            self.assertEqual(80,item.quality)

# Aged Brie Test Cases
    def test_aged_brie_before_expiry(self):
        item = Item("Aged Brie",10,20)
        gilded_rose = GildedRose([item])

        gilded_rose.update_quality()

        self.assertEqual(9,item.sell_in)
        self.assertEqual(21, item.quality)

    def test_aged_brie_max_quality(self):
        item = Item("Aged Brie",5,50)
        gilded_rose = GildedRose([item])

        gilded_rose.update_quality()

        self.assertEqual(4,item.sell_in)
        self.assertEqual(50,item.quality)

    def test_aged_brie_after_expiry(self):
        item = Item("Aged Brie",0,20)
        gilded_rose = GildedRose([item])
    
        gilded_rose.update_quality()
    
        self.assertEqual(-1,item.sell_in)
        self.assertEqual(22, item.quality)

    def test_aged_brie_max_quality_after_expiry(self):
        item = Item("Aged Brie",-1,49)
        gilded_rose = GildedRose([item])

        gilded_rose.update_quality()

        self.assertEqual(-2,item.sell_in)
        self.assertEqual(50, item.quality)

# BackStage Passes Test Cases
    def test_backstage_pass_more_than_10_days(self):
        # Arrange
        item = Item("Backstage passes to a TAFKAL80ETC concert", 11, 20)
        gilded_rose = GildedRose([item])

        gilded_rose.update_quality()

        self.assertEqual(10,item.sell_in)
        self.assertEqual(21,item.quality)

    def test_backstage_pass_within_10_days(self):
        # Arrange
        item = Item("Backstage passes to a TAFKAL80ETC concert", 10, 20)
        gilded_rose = GildedRose([item])
        # Act
        gilded_rose.update_quality()
    
        self.assertEqual(9,item.sell_in)
        self.assertEqual(22,item.quality)

    def test_backstage_pass_within_5_days(self):
        item = Item("Backstage passes to a TAFKAL80ETC concert", 5, 20)
        gilded_rose = GildedRose([item])

        gilded_rose.update_quality()

        self.assertEqual(4, item.sell_in)
        self.assertEqual(23,item.quality)

    def test_backstage_max_quality(self):
        item = Item("Backstage passes to a TAFKAL80ETC concert", 5, 49)
        gilded_rose = GildedRose([item])

        gilded_rose.update_quality()

        self.assertEqual(4,item.sell_in)
        self.assertEqual(50,item.quality)

    def test_backstage_pass_at_expiry(self):
        # Arrange
        item = Item("Backstage passes to a TAFKAL80ETC concert", 0, 20)
        gilded_rose = GildedRose([item])

        #Act
        gilded_rose.update_quality()

        #Assert
        self.assertEqual(-1,item.sell_in)
        self.assertEqual(0, item.quality)

    def test_backstage_pass_after_expiry(self):
        item = Item("Backstage passes to a TAFKAL80ETC concert", -1, 0)
        gilded_rose = GildedRose([item])

        gilded_rose.update_quality()

        self.assertEqual(-2,item.sell_in)
        self.assertEqual(0,item.quality)

    



        
if __name__ == '__main__':
    unittest.main()
