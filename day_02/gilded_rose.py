# -*- coding: utf-8 -*-

AGED_BRIE = "Aged Brie"
BACKSTAGE_PASS = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"

MAX_QUALITY = 50
MIN_QUALITY = 0

DOUBLE_INCREASE_THRESHOLD = 11
TRIPLE_INCREASE_THRESHOLD = 6
EXPIRY_THRESHOLD = 0


class GildedRose(object):

    def __init__(self, items):
        self.items = items

    def _increase_quality(self, item):
        if item.quality < MAX_QUALITY:
            item.quality += 1

    def update_quality(self):
        for item in self.items:
            if item.name != AGED_BRIE and item.name != BACKSTAGE_PASS:
                if item.quality > MIN_QUALITY:
                    if item.name != SULFURAS:
                        item.quality = item.quality - 1
            else:
                if item.quality < MAX_QUALITY:
                    self._increase_quality(item)

                    if item.name == BACKSTAGE_PASS:
                        if item.sell_in < DOUBLE_INCREASE_THRESHOLD:
                            self._increase_quality(item)

                        if item.sell_in < TRIPLE_INCREASE_THRESHOLD:
                            self._increase_quality(item)

            if item.name != SULFURAS:
                item.sell_in = item.sell_in - 1

            if item.sell_in < EXPIRY_THRESHOLD:
                if item.name != AGED_BRIE:
                    if item.name != BACKSTAGE_PASS:
                        if item.quality > MIN_QUALITY:
                            if item.name != SULFURAS:
                                item.quality = item.quality - 1
                    else:
                        item.quality = item.quality - item.quality
                else:
                    self._increase_quality(item)


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)