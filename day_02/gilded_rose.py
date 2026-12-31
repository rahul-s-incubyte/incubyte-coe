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

    def _decrease_quality(self, item):
        if item.quality > MIN_QUALITY:
            if item.name != SULFURAS:
                item.quality -= 1

    def _update_backstage_quality(self, item):
        if item.quality < MAX_QUALITY:
            self._increase_quality(item)

            if item.sell_in < DOUBLE_INCREASE_THRESHOLD:
                self._increase_quality(item)

            if item.sell_in < TRIPLE_INCREASE_THRESHOLD:
                self._increase_quality(item)

    def update_quality(self):
        for item in self.items:
            self._update_daily_quality(item)
            self._update_sell_in(item)
            self._apply_expiry_rules(item)


    def _update_daily_quality(self, item):
        quality_handlers = {
            AGED_BRIE: self._increase_quality,
            BACKSTAGE_PASS: self._update_backstage_quality
        }

        handler = quality_handlers.get(  # if found aged brie , backstage brie ---> increase quality ---> 
            item.name,
            self._decrease_quality  # if not found ---> sulfras or normal quality ---> call decrease quality
        ) # ---> decrease for normal , if sulfras then skip

        handler(item)

    def _update_sell_in(self, item):
        if item.name != SULFURAS:
            item.sell_in -= 1

    def _reset_quality(self, item):
        item.quality = item.quality - item.quality
    def _apply_expiry_rules(self,item):
        if item.sell_in < EXPIRY_THRESHOLD:
            expiry_handlers = {
            AGED_BRIE: self._increase_quality,
            BACKSTAGE_PASS: self._reset_quality
            }

            handler = expiry_handlers.get(
                item.name,
                self._decrease_quality
            )

            handler(item)

class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)