"""修訂版 Artifex 擴充職業／次要。只登錄已做效果的卡。"""

from oyster_omelette.cards import minor, occupation

ARTIFEX_CARDS = (
    minor(
        "A004",
        "踢腳板",
        traveling=True,
        cost=(("food", 2),),
        alts=((("grain", 1),),),
    ),
    minor("A007", "園丁刀", traveling=True, cost=(("wood", 1),)),
    minor(
        "A008",
        "食物籃",
        traveling=True,
        cost=(("reed", 1),),
        prereq="2 Occupations and 2 Improvements",
    ),
    minor("A042", "林湖小屋", cost=(("clay", 2),), vp=1),
    minor("A051", "流網船", cost=(("wood", 1), ("reed", 1)), vp=1),
    occupation("A117", "運木人"),
)
