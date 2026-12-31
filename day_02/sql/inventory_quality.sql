select
    item_name,
    sell_in,
    quality
from inventory_snapshots
qualify row_number() over (partition by item_name order by updated_at desc) = 1;
