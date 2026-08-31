"""產生的卡牌中英說明。由 database/gen_card_text.py 產生，勿手改。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CardText:
    zh: str
    en: str


CARD_TEXT: dict[str, CardText] = {
    "A001": CardText(
        zh="你可以立即免費建造1間馬廄，但必須建造在包含恰好1塊農地的圈地內。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="You can immediately build a stable at no cost, but only if you place it in a pasture covering exactly 1 farmyard space.",
    ),
    "A002": CardText(
        zh="你立即犁1塊田。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="Immediately plow 1 field.",
    ),
    "A004": CardText(
        zh="你立即獲得與你房間數量相同的木頭，若你的房間數量多於你的家庭成員，則你額外獲得1根木頭。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="You immediately get 1 wood for each room you have. If you have more rooms than people, you get 1 additional wood.",
    ),
    "A005": CardText(
        zh="你的個人供應區每有2塊磚頭，立即獲得1塊磚頭。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="You immediately get 1 clay for every 2 clay you already have in your supply.",
    ),
    "A006": CardText(
        zh="若你有井/木工坊/陶藝工坊/蘆葦工坊，你立即獲得1顆石頭/1根木頭/1塊磚頭/1綑蘆葦。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="If you have the Well, Joinery, Pottery, and/or Basketmaker's Workshop, you immediately get 1 stone, 1 wood, 1 clay, and/or 1 reed, respectively.",
    ),
    "A007": CardText(
        zh="你的每個麥田讓你立即獲得1份食物，你的每個蔬菜田讓你立即獲得1份麥子。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="You immediately get 1 food for each grain field you have and 1 grain for each vegetable field you have.",
    ),
    "A008": CardText(
        zh="你立即獲得1份麥子和1份蔬菜。在打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="You immediately get 1 grain and 1 vegetable.",
    ),
    "A009": CardText(
        zh="你立即獲得1頭牛（此卡效果等於你用1隻羊換取1頭牛）。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="You immediately get 1 cattle. (Effectively, you are exchanging 1 sheep for 1 cattle.)",
    ),
    "A012": CardText(
        zh="你的每個圈地（不論有無馬廄）可額外容納至多2隻動物。",
        en="Each of your pastures (with or without a stable) can hold up to 2 more animals.",
    ),
    "A016": CardText(
        zh="當你打出此卡時，立即獲得1塊磚頭。當你建造柵欄時，可以支付磚頭來替代木頭。",
        en="When you play this card, you immediately get 1 clay. You can use clay instead of wood to build fences.",
    ),
    "A019": CardText(
        zh="在目前回合數加上5的回合行動格上放1張農田板塊，在該回合開始時，你可以將該板塊放入你的農莊。",
        en="Add 5 to the current round and place 1 field tile on the corresponding round space. At the start of that round, you can plow the field.",
    ),
    "A020": CardText(
        zh="當你打出此卡時，你立即犁至多2塊田。",
        en="When you play this card, you can immediately plow up to 2 fields.",
    ),
    "A024": CardText(
        zh="你每次使用「犁田」或「耕作」行動格時，可以額外執行一次「烤麵包」行動。",
        en='Each time you use the "Farmland" or "Cultivation" action space, you get an additional "Bake Bread" action.',
    ),
    "A026": CardText(
        zh="你可使用任何一個「增加家庭成員」行動格，即使該行動格上已有其他玩家的家庭成員。",
        en='You can use any "Wish for Children" action space even if it is occupied by one other player\'s person.',
    ),
    "A030": CardText(
        zh="每當你執行「烤麵包」行動，你可以使用此卡將恰好1份麥子轉換為2份食物和1分紅利分數。",
        en='Each time you take a "Bake Bread" action, you can use this card to exchange exactly 1 grain for 2 food and 1 bonus point.',
    ),
    "A031": CardText(
        zh="遊戲結束計分時，你每有1張主要發展卡獲得1分，你得分上限為你的農莊中的空地數量。",
        en="During scoring, you get 1 bonus point for each major improvement you have, up to the number of your unused farmyard spaces.",
    ),
    "A032": CardText(
        zh="遊戲結束計分時，若你的圈地至少包含6/7/8/10個區域，你獲得1/2/3/4分紅利分數。",
        en="During scoring, if your pastures cover at least 6/7/8/10 farm yard spaces, you get 1/2/3/4 bonus points.",
    ),
    "A033": CardText(
        zh="遊戲尚餘的每個完整回合(不含本回合)都讓你立即獲得1分紅利分數及2份食物。",
        en="For each complete round left to play, you immediately get 1 bonus point and 2 food.",
    ),
    "A037": CardText(
        zh="每當你翻修時，你可以支付1根木頭獲得1分和1份麥子。",
        en="Each time you renovate, you can also pay 1 wood to get 1 bonus point and 1 grain.",
    ),
    "A038": CardText(
        zh="遊戲結束計分時，若你住在木/磚/石屋，你獲得3/2/0分紅利分數。",
        en="During scoring, if you live in a wooden/clay/stone house by then, you get 3/2/0 bonus points.",
    ),
    "A041": CardText(
        zh="你每次將火爐升級為壁爐時，你立即獲得2根木頭和1份蔬菜。",
        en="Each time you upgrade a Fireplace to a Cooking Hearth, you immediately get 2 wood and 1 vegetable (not retroactively).",
    ),
    "A042": CardText(
        zh="你每次使用「釣魚」/「3根木頭」累積行動格時，你獲得1根木頭/1份食物。",
        en='Each time you use the "Fishing"/"Forest" accumulation space, you also get 1 wood/food.',
    ),
    "A043": CardText(
        zh="每當你在你的回合輪次中建造1棟或更多馬廄時，在接下來的3個回合行動格上各放上1份食物。你在這些回合開始時，領取該格上的食物。",
        en="Each time you build 1 or more stables in one turn, you place 1 food on each of the next 3 round spaces. At the start of these rounds, you get the food.",
    ),
    "A044": CardText(
        zh="在接下來的3個回合行動格上各放1份食物。你在這些回合開始時，領取該格上的食物。",
        en="Place 1 food on each of the next 3 round spaces. At the start of these rounds, you get the food.",
    ),
    "A045": CardText(
        zh="一旦你不再住在木屋，在之後的6個回合行動格各放上1份食物。在這些回合開始時，領取該格上的食物。",
        en="Once you no longer live in a wooden house, place 1 food on each of the next 6 round spaces. At the start of these rounds, you get the food.",
    ),
    "A046": CardText(
        zh="你每次使用「1隻羊」累積行動格時，在接下來的2個回合行動格上各放1份食物。你在這些回合開始時，領取該格上的食物。",
        en='Each time you use the "Sheep Market" accumulation space, place 1 food on each of the next 2 round spaces. At the start of these rounds, you get the food.',
    ),
    "A047": CardText(
        zh="立即在接下來的回合行動格上各放1份食物，回合數等同於你已建造的柵欄數量。你在這些回合開始時，領取該格上的食物。",
        en="Immediately place 1 food on each of the next round spaces, up to the number of fences you have built. At the start of these rounds, you get the food.",
    ),
    "A049": CardText(
        zh="每當準備階段時，有1綑蘆葦被加到非空的「1綑蘆葦」累積行動格，你獲得1份食物。",
        en='Each time 1 reed is placed on a non-empty "Reed Bank" accumulation space during the preparation phase, you get 1 food.',
    ),
    "A050": CardText(
        zh="每當有玩家（包含你）使用「牛市」累積行動格時，你獲得3份食物，每位其他玩家獲得1份食物。",
        en='Each time any player (including you) uses the "Cattle Market" accumulation space, you get 3 food, and each other player gets 1 food.',
    ),
    "A051": CardText(
        zh="你每次使用「釣魚」累積行動格時，你獲得額外2份食物。",
        en='Each time you use the "Fishing" accumulation space, you get an additional 2 food.',
    ),
    "A052": CardText(
        zh="你每次使用木頭累積行動格時，若「1頭野豬」累積行動格上有至少1頭豬，則你額外獲得2份食物。",
        en='Each time you use a wood accumulation space while there is at least 1 wild boar on the "Pig Market" accumulation space, you also get 2 food.',
    ),
    "A053": CardText(
        zh="在每回合的結束階段中，若你在同回合的行動階段獲得至少7份建築資源，你獲得2份食物。",
        en="In the returning home phase of each round, if you gained at least 7 building resources in the preceding work phase, you get 2 food.",
    ),
    "A055": CardText(
        zh="你每次購買一張主要發展卡或打出一張次要發展卡（含此卡）後，你獲得1份食物。",
        en="Each time after you build an improvement, including this one, you get 1 food.",
    ),
    "A056": CardText(
        zh="你每次使用木頭累積行動格後，可立即用2根木頭換取3份食物，將這2根木頭放在該累積行動格上。",
        en="Immediately after each time you use a wood accumulation space, you can exchange 2 wood for 3 food. If you do, place those 2 wood on the accumulation space.",
    ),
    "A057": CardText(
        zh="當你打出此卡，若你有至少1/3/4隻羊，你立即得到2/3/4份食物。若你有至少1/2/3隻牛，你立即得到2/3/4份食物。",
        en="When you play this card, if you have at least 1/3/4 sheep, you immediately get 2/3/4 food. The same applies if you have at least 1/2/3 cattle.",
    ),
    "A060": CardText(
        zh="在任何時候：1羊 -> 3食物, 1牛 -> 5食物, 1蔬菜 -> 4食物, 「烤麵包」行動：1麥子 -> 2食物",
        en='At any time: Vegetable → 4 Food; Sheep → 3 Food; Cattle → 5 Food "Bake Bread" action: Grain → 2 Food',
    ),
    "A063": CardText(
        zh="在緊接著收成回合之後的回合（第5、8、10、12、14回合）中，每當你執行1次「烤麵包」行動，你額外獲得3份食物。",
        en='Each time you take a "Bake Bread" action in a round immediately following a harvest, you get 3 additional food.',
    ),
    "A064": CardText(
        zh="在每個收成階段的收割階段，你每收割1塊麥田，你就獲得1份食物。",
        en="In the field phase of each harvest, you get 1 food for each grain field that you harvest.",
    ),
    "A065": CardText(
        zh="每當你執行無附加條件的「播種」行動前，你獲得1份麥子。",
        en='Each time before you take an unconditional "Sow" action, you get 1 grain.',
    ),
    "A066": CardText(
        zh="你每次使用動物累積行動格時，若你已經飼養該種動物，則你獲得1份麥子。",
        en="Each time you use an animal accumulation space while already having an animal of that type, you get 1 grain.",
    ),
    "A067": CardText(
        zh="你每次使用「小麥種子」行動格時，額外獲得1份小麥。",
        en='Each time you use the "Grain Seeds" action space, you get 1 additional grain.',
    ),
    "A068": CardText(
        zh="你每次建造柵欄的數量大於或等於當前回合數時，你立即獲得1份蔬菜。",
        en="Each time you build a number of fences equal to or greater than the current round, you immediately get 1 vegetable.",
    ),
    "A069": CardText(
        zh="在目前回合數加上4、7與9的回合行動格中各放1份蔬菜。你在這些回合開始時，領取該格上的蔬菜。",
        en="Add 4, 7, and 9 to the current round and place 1 vegetable on each corresponding round space. At the start of these rounds, you get the vegetable.",
    ),
    "A071": CardText(
        zh="任何時候，你可以從其上有至少2份作物的農田上，移動1份作物到一塊空農田上。",
        en="At any time, you can move 1 crop from a planted field containing at least 2 crops to an empty field.",
    ),
    "A074": CardText(
        zh="每當你在你的回合輪次中建造至少1棟馬廄，在接下來的3個回合的行動格上各放上1根木頭。你在這些回合開始時領取該格上的木頭。",
        en="Each time you build 1 or more stables on your turn, place 1 wood on each of the next 3 round spaces. At the start of these rounds, you get the wood.",
    ),
    "A075": CardText(
        zh="你的每張發展卡費用都減少1根木頭。",
        en="Every improvement costs you 1 wood less.",
    ),
    "A076": CardText(
        zh="每回合工作階段開始時，若你有至少1塊磚頭，你可以用恰好1份麥子換取2塊磚頭和1份食物。",
        en="At the start of each work phase, if you have at least 1 clay in your supply, you can exchange exactly 1 grain for 2 clay and 1 food.",
    ),
    "A078": CardText(
        zh="你每次使用「釣魚」累積行動格時，額外獲得1份食物與1綑蘆葦。",
        en='Each time you use the "Fishing" accumulation space, you get an additional 1 food and 1 reed.',
    ),
    "A079": CardText(
        zh="每當你執行無附加條件的「播種」行動在至少1塊田上種植蔬菜時，你獲得1塊磚頭和1顆石頭。",
        en='Each time you take an unconditional "Sow" action planting vegetables in at least 1 field, you get 1 clay and 1 stone.',
    ),
    "A080": CardText(
        zh="你每次使用一個石頭累積行動格時，額外獲得1塊石頭。",
        en="Each time you use a stone accumulation space, you get 1 additional stone.",
    ),
    "A083": CardText(
        zh="你每次圈出1個佔地至少4個區域的新圈地時，立即獲得2隻羊，將其安置於此新圈地中。",
        en="Each time you fence a new pasture covering at least 4 farmyard spaces, you immediately get 2 sheep on this pasture.",
    ),
    "A086": CardText(
        zh="當你打出此卡時，立即選擇獲得1根木頭或1份小麥。你的每個房間皆可安置1隻任意種類的動物，而非整棟房舍裡只能養一隻寵物。",
        en="When you play this card, you immediately get your choice of 1 wood or 1 grain. Instead of just 1 animal total, you can keep any 1 animal in each room of your house.",
    ),
    "A087": CardText(
        zh="當你翻修房舍時，可以將木屋直接翻修成石屋，不須先翻修成磚屋。",
        en="You can renovate your wooden house directly to stone without renovating it to clay first.",
    ),
    "A088": CardText(
        zh="你每次執行「建造柵欄」行動時，所建造的柵欄中，其中3根不須支付木頭。",
        en='Each time you take a "Build Fences" action, you do not have to pay wood for 3 of the fences you build.',
    ),
    "A089": CardText(
        zh="在當前回合增加3、6、9回合的行動格上各放1個馬廄。你在這些回合開始時，你可以免費建造這些馬廄。",
        en="Add 3, 6, and 9 to the current round. You can place 1 stable on each corresponding round space. A the start of these rounds (not earlier), you can build the stable at no cost.",
    ),
    "A090": CardText(
        zh="一旦你住在石屋中，在每回合開始時，可以支付1份食物來犁1塊田。",
        en="Once you live in a stone house, at the start of each round, you can pay 1 food to plow 1 field.",
    ),
    "A091": CardText(
        zh="你每次使用木頭累積行動格時，你可以支付3份食物犁1塊田。",
        en="Each time you use a wood accumulation space, you can also play 3 food to plow 1 field.",
    ),
    "A092": CardText(
        zh="你可以支付1份食物，讓你在本回合新增的家庭成員執行一個行動，執行行動後，該家庭成員不再算是「新生兒」。",
        en='For 1 food, you can take an action with offspring in the same round you get it. If you do, the offspring does not count as "newborn".',
    ),
    "A098": CardText(
        zh="遊戲結束計分時，你的每棟圈地外馬廄讓你獲得1分紅利分數。",
        en="During scoring, you get 1 bonus point for each unfenced stable in your farmyard.",
    ),
    "A099": CardText(
        zh="遊戲結束計分時，你的每個包含至少3塊農地的圈地讓你獲得2分。",
        en="During scoring, you get 2 bonus points of reach pasture you have covering at least 3 farmyard spaces.",
    ),
    "A101": CardText(
        zh="遊戲結束計分時，你擁有的每個有「鍋子」符號的發展卡讓你額外獲得1分。",
        en="During scoring, you get 1 bonus point for each cooking improvement you have.",
    ),
    "A102": CardText(
        zh="如圖所示，將貨物由下至上依序疊在此卡上(蔬菜、磚頭、蘆葦、蔬菜、石頭、蘆葦、麥子、木頭)，你可在任何時候支付1份食物換取此貨物堆頂的1份貨物。",
        en="Pile the following goods on this card (wood, grain, reed, stone, vegetable, clay, reed, vegetable). At any time, you can buy the top good for 1 food.",
    ),
    "A103": CardText(
        zh="每當你從食物累積行動格上取得1/2/3+份食物時，你獲得1份蔬菜/1份麥子/1綑蘆葦。",
        en="Each time you take 1/2/3+ food from a food accumulation space, you also get 1 vegetable/grain/reed.",
    ),
    "A104": CardText(
        zh="在每個收成階段的收割階段，每個木頭累積行動格上若有恰好2根木頭/至少3根木頭，則你獲得1根木頭/1份食物。",
        en="In the field phase of each harvest, you get 1 wood/1 food for each wood accumulation space with exactly 2 wood/at least 3 wood.",
    ),
    "A105": CardText(
        zh="每當你獲得1塊新農田板塊，你獲得1塊磚頭和1份食物。",
        en="For each new field tile you get, you also get 1 clay and 1 food.",
    ),
    "A106": CardText(
        zh="在每個收成階段的收割階段，每當你從田上收成最後1份麥子/蔬菜時，你可以獲得2/1份食物。",
        en="In the field phase of each harvest, each time you take the last grain/vegetable from a field, you also get 2 food/1 food.",
    ),
    "A107": CardText(
        zh="每當你在回合中派遣了你的第1/2/3位人員至恰好有5/4/3份建築資源的建築資源累積行動格時，你獲得1份食物。",
        en="Each time you place your 1st/2nd/3rd person in a round on a building resource accumulation space with exactly 5/4/3 building resources, you get 1 food.",
    ),
    "A108": CardText(
        zh="你每次使用木頭累積行動格後，可以立即用1根木頭換取2份食物，將用來轉換的木頭放在該累積行動格上。",
        en="Immediately after each time you use a wood accumulation space, you can exchange 1 wood for 2 food. If you do, place the wood on the accumulation space.",
    ),
    "A109": CardText(
        zh="每當你執行「打1張主要或次要發展卡」行動打出1張你手上的發展卡時，你額外獲得3份食物。",
        en='Each time you take a "Major or Minor Improvement" action to play an improvement from your hand, you also get 3 food.',
    ),
    "A110": CardText(
        zh="你每次擴建至少1個磚造房間或將磚屋翻修成石屋時，獲得3份食物。",
        en="Each time you build at least 1 clay room or renovate your house from clay to stone, you also get 3 food.",
    ),
    "A111": CardText(
        zh="你每次擴建至少1個房間時，可以在接下來4個回合行動格上各放1份食物。你在這些回合開始時，領取該格上的食物。",
        en="Each time you build at least 1 room, you can place 1 food on each of the next 4 round spaces. At the start of these rounds, you get the food.",
    ),
    "A112": CardText(
        zh="當你打出此卡時，立即獲得1份小麥。在收成階段的收割作物步驟中，你可以從你的每塊麥田上額外收割1份小麥。",
        en="When you play this card, you immediately get 1 grain. In the field phase of each harvest, you can harvest 1 additional grain from each of your grain fields.",
    ),
    "A114": CardText(
        zh="你每次使用「臨時工」行動格時，額外獲得1份小麥。從第6回合起，你可改為額外獲得1份蔬菜。",
        en='Each time you use the "Day Laborer" action space, you get 1 additional grain. From round 6 on, you can choose to get 1 vegetable instead.',
    ),
    "A115": CardText(
        zh="你每次使用木頭累積行動格時，你獲得1次對恰好1塊農田執行「播種」的行動。",
        en='Each time you use a wood accumulation space, you also get a "Sow" action for exactly 1 field.',
    ),
    "A116": CardText(
        zh="你每次使用一個木頭累積行動格時，額外獲得1根木頭。",
        en="Each time you use a wood accumulation space, you get 1 additional wood.",
    ),
    "A117": CardText(
        zh="當你打出此卡時，你立即得到與你面前的發展卡相同數量的木頭。",
        en="When you play this card, you immediately get 1 wood fore each improvement in front of you.",
    ),
    "A118": CardText(
        zh="在每個收穫階段的收成階段，你獲得1根木頭，且你可以額外支付1份食物購買1根木頭，至多可支付2份食物購買。",
        en="In the field phase of each harvest, you get 1 wood and you can buy up to 2 additional wood for 1 food each.",
    ),
    "A119": CardText(
        zh="你每次使用「犁1塊農田」、「拿1份麥子」、「播種和/或烤麵包」或「犁1塊農田和/或播種」行動格，在該次行動結束時，你獲得1根木頭。",
        en='Each time you use the "Farmland", "Grain Seeds", Grain Utilization", or "Cultivation" action space, at the end of that turn, you get 1 wood.',
    ),
    "A120": CardText(
        zh="一旦你的木屋翻修成其他等級，在接下來的5個回合行動格中各放2塊磚頭。你在這些回合開始時，領取該格上的磚頭。",
        en="Once you no longer live in a wooden house, place 2 clay on each of the next 5 round spaces. At the start of these rounds, you get the clay.",
    ),
    "A121": CardText(
        zh="當你打出此卡以及使用「打出1張職業卡」行動格及使用「1塊磚頭」累積行動格後，你獲得1塊磚頭。",
        en='When you play this card and each time after you use a "Lessons" action space or the "Clay Pit" accumulation space, you get 1 clay.',
    ),
    "A122": CardText(
        zh="每當你使用「播種和/或烤麵包」行動格時，你可以獲得2塊磚頭和1根木頭。",
        en='Each time you use the "Grain Utilization" action space, you also get 2 clay and 1 wood.',
    ),
    "A123": CardText(
        zh="你每次擴建或翻修房舍時，可以支付1根木頭來替代剛好2塊磚頭或2塊石頭的費用，但每個房間/行動僅限一次。",
        en="Each time you build a room/renovate, but only once per room/action, you can replace exactly 2 clay or 2 stone with 1 wood.",
    ),
    "A124": CardText(
        zh="你每次使用第5到第7回合的行動格之前，你獲得1塊石頭。",
        en="Each time before you use an action space card on round spaces 5 to 7, you get 1 stone.",
    ),
    "A125": CardText(
        zh="打出此卡時，若你住在磚屋中，且剛好只有兩個房間，你立即獲得3塊磚頭、2綑蘆葦與2塊石頭。",
        en="When you play this card, if you live in a clay house with exactly 2 rooms, you immediately get 3 clay, 2 reed, and 2 stone.",
    ),
    "A126": CardText(
        zh="每當你使用第1/2/3/4回合行動格之前，你獲得1根木頭/1塊磚頭/1綑蘆葦/1顆石頭。",
        en="Each time before you use an action space card on round spaces 1/2/3/4, you get 1 wood/clay/reed/stone.",
    ),
    "A133": CardText(
        zh="遊戲結束計分時，若你面前有至少5/6/7/8/9/10張發展卡，則獲得2/3/4/5/7/9分紅利分數。\n(沼澤農夫中不含泥沼主發)",
        en="During the scoring, you get 2/3/4/5/7/9 bonus points for having at least 5/6/7/8/9/10 improvements in front of you.",
    ),
    "A134": CardText(
        zh="當你打出此卡時，你立即獲得1根木頭和1塊磚頭。遊戲結束計分時，你的每個恰好達到容量上限的圈地獲得1分。",
        en="When you play this card, you immediately get 1 wood and 1 clay. During scoring, you get 1 bonus point for each pasture you have holding the maximum number of animals.",
    ),
    "A138": CardText(
        zh="你每次使用「釣魚」累積行動格時，可以支付1根木頭來獲得1綑蘆葦和等同家庭成員數的食物。",
        en='Each time you use the "Fishing" accumulation space you can also pay 1 wood to get 1 food for each person you have, and 1 reed',
    ),
    "A139": CardText(
        zh="當你打出此卡時，你立即獲得執行1次「打1張主要發展卡」行動來購買1張火爐。你每次使用「2塊磚頭」累積行動格時，你得到1份食物。",
        en='When you play this card, you immediately get a "Major Improvement" action to build a Fireplace. Each time you use the "Hollow" accumulation space, you also get 1 food.',
    ),
    "A141": CardText(
        zh="在每回合的返家階段，若「臨時工」和「拿1份麥子」兩個行動格都被佔據，你獲得1份蔬菜。",
        en='At the start of the returning home phase of each round, if both the "Day Laborer" and "Grain Seeds" action spaces are occupied, you get 1 vegetable.',
    ),
    "A143": CardText(
        zh="你執行發展卡、擴建房舍和翻修房舍行動時，皆可少支付1塊石頭。",
        en="Every improvement, room, and renovation costs you 1 stone less.",
    ),
    "A145": CardText(
        zh="在每個收成階段結束後，你從公共供應區獲得1綑蘆葦。",
        en="At the end of each harvest, you get 1 reed from the general supply.",
    ),
    "A146": CardText(
        zh="你每次從食物累積行動格，取得恰好2/3/4/5份食物時，你額外獲得1份石頭/蘆葦/磚頭/木頭。（若你取得6份以上的食物，則不會獲得額外的貨物）",
        en="Each time you take exactly 2/3/4/5 food from a food accumulation space, you also get 1 stone/reed/clay/wood. (If you take 6 or more food, you do not get a bonus good).",
    ),
    "A147": CardText(
        zh="你每次使用「羊市」、「豬市」或「牛市」累積行動格時，可以支付1份食物來額外換取1隻同種類的動物。",
        en='Each time you use the "Sheep Market", "Pig Market", "or "Cattle Market" accumulation space, you can buy 1 additional animal of the respective type for 1 food.',
    ),
    "A153": CardText(
        zh="在你打出此卡後，你第1次擁有5頭野豬時你立即獲得3分。",
        en="The first time after you play this card that you have 5 wild boars on your farm, you immediately get 3 bonus points.",
    ),
    "A155": CardText(
        zh="你每次使用「賣藝」累積行動格時，額外獲得1根木頭和1份小麥。",
        en='Each time you use the "traveling Players" accumulation space, you get an additional 1 wood and 1 grain.',
    ),
    "A157": CardText(
        zh="每回合返家階段開始時，若至少有1個「打1張職業卡」行動格未被佔用，你獲得1份食物。",
        en='At the start of each returning home phase, if at least one "Lessons" action space is unoccupied, you get 1 food.',
    ),
    "A160": CardText(
        zh="每次其他玩家使用「賣藝」累積行動格時，你獲得1份食物和1根木頭，之後你可立即支付2份食物來換取剛好1份蔬菜。",
        en='Each time another player uses the "Traveling Players" accumulation space, you get 1 food and 1 wood. Immediately after, you can buy exactly 1 vegetable for 2 food.',
    ),
    "A163": CardText(
        zh="你每次派遣你的第1/2/3/4/5位人員去使用「1綑蘆葦、1顆石頭與1份食物」行動格時，你額外獲得1根木頭/1塊磚頭/1綑蘆葦/1顆石頭/1顆石頭。",
        en='Each time you use the "Resource Market" action space with the 1st/2nd/3rd/4th/5th person you place, you also get 1 wood/clay/reed/stone/stone.',
    ),
    "A165": CardText(
        zh="當你打出此卡時，立即獲得1頭野豬。你的野豬將在第12回合結束前進行一次「繁殖牲畜」步驟（若屆時有空間安置新生小豬）。",
        en="When you play this card, you immediately get 1 wild boar. Your wild boar breed at the end of round 12 (if there is room for the new wild boar).",
    ),
    "A168": CardText(
        zh="每當你使用「打1張職業卡」行動格之後，你可以花費0/1/2份食物來購買1頭羊/豬/牛。",
        en='Immediately after each time you use a "Lessons" action space, you can also buy 1 sheep/wild boar/cattle for 0/1/2 food.',
    ),
    "B002": CardText(
        zh="你立即將1個區域圈成圈地，不須支付木頭（若你已有圈地，該新圈地必須緊鄰既有的圈地）。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="Immediately fence a farmyard space, without paying wood for the fences. (If you already have pastures, the new one must be adjacent to an existing one.)",
    ),
    "B008": CardText(
        zh="你立即獲得1份蔬菜（此卡效果等於你用1份小麥換取1份蔬菜）。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="You immediately get 1 vegetable. (Effectively, you are exchanging 1 grain for 1 vegetable).",
    ),
    "B010": CardText(
        zh="此卡視為一個房間，供一位家庭成員居住。",
        en="This card provides room for 1 person.",
    ),
    "B013": CardText(
        zh="你每擴建一個木造房間，只須支付2根木頭與2綑蘆葦。",
        en="Wooden rooms only cost you 2 wood and 2 reed each.",
    ),
    "B016": CardText(
        zh="當你打出此卡時，立即獲得1份食物。每次你翻修房舍時，不須支付木頭即可建設一棟馬廄。",
        en="When you play this card, you immediately get 1 food. Each time you renovate, you can also build a stable without paying wood.",
    ),
    "B019": CardText(
        zh="在此卡上放置2張農田板塊。遊戲中你可以使用以下效果2次：當你使用「犁田」行動格時，額外拿取此卡上的1張農田板塊放入你的農莊。",
        en='Place 2 field tiles on this card. Twice this game, when you use the "Farmland" action space, you can also plow 1 field from this card.',
    ),
    "B024": CardText(
        zh="你可連續派遣剛好2位家庭成員執行行動，每當你讓其中至少1位使用「羊市」、「豬市」或「牛市」累積行動格時，便能如此做。",
        en='You can place exactly two people immediately after one another if at least one of them uses the "Sheep Market", "Pig Market", or "Cattle Market" accumulation space.',
    ),
    "B025": CardText(
        zh="當你打出此卡時，立即獲得1份食物。你每打出一張職業卡，可以額外執行一次「烤麵包」行動。",
        en='When you play this card, you immediately get 1 food. For each occupation you play, you get an additional "Bake Bread" action.',
    ),
    "B033": CardText(
        zh="當你打出此卡時，遊戲尚餘的每個完整回合（不含本回合），都讓你立即獲得1分紅利分數。直到遊戲結束，你不能再翻修房舍。",
        en="When you play this card, you immediately get 1 bonus point for each complete round left to play. You may no longer renovate your house.",
    ),
    "B036": CardText(
        zh="你必須為你的每位家庭成員各支付1塊磚頭和1份食物，才能打出此卡。",
        en="For each person you have, you must pay an additional 1 clay and 1 food to play this card.",
    ),
    "B039": CardText(
        zh="在每次收成階段的收割作物步驟中，若你有至少1/4/7隻羊，便獲得1/2/3份食物。遊戲結束計分時，你每有3隻羊便獲得1分紅利分數。",
        en="In the field phase of each harvest, if you have at least 1/4/7 sheep, you get 1/2/3 food. During scoring, you get 1 bonus point for every 3 sheep.",
    ),
    "B045": CardText(
        zh="在接下來的3個回合行動格上各放1份食物，你在這些回合開始時，領取該格上的食物。",
        en="Place 1 food on each of the next 3 round spaces. At the start of these rounds, you get the food.",
    ),
    "B047": CardText(
        zh="你每次使用「釣魚」累積行動格時，在接下來3個回合行動格上各放1份食物。你在這些回合開始時，領取該格上的食物。",
        en='Each time you use the "Fishing" accumulation space, place 1 food on each of the next 3 round spaces. At the start of these rounds, you get the food.',
    ),
    "B050": CardText(
        zh="在每次收成階段的收割作物步驟中，你每有3隻羊便獲得1份食物，每有2頭牛便獲得1份食物。",
        en="In the field phase of each harvest, you get 1 food for every 3 sheep and 1 food for every 2 cattle you have.",
    ),
    "B056": CardText(
        zh="你每次使用「釣魚」累積行動格上方的四個累積行動格之一，便額外獲得1份食物。",
        en='Each time you use one of the four action spaces above the "Fishing" accumulation space, you get 1 additional food.',
    ),
    "B057": CardText(
        zh="每回合開始時，若你住在木屋，便獲得1份食物。",
        en="At the start of each round, if you live in a wooden house, you get 1 food.",
    ),
    "B061": CardText(
        zh="在每次收成階段的收割作物步驟開始時，若你有至少1塊麥田、1塊蔬菜田和1塊空農田，便獲得3份食物。",
        en="At the start of the field phase of each harvest, if you have at least 1 grain field, 1 vegetable field, and 1 empty field, you get 3 food.",
    ),
    "B062": CardText(
        zh="你每次使用「小麥種子」行動格時，若「犁田」行動格已被佔據，便額外獲得3份食物。",
        en='Each time you use the "Grain Seeds" action space, if the "Farmland" action space is occupied you also get 3 food.',
    ),
    "B066": CardText(
        zh="在第5、8、11和14回合行動格上各放1份小麥（僅在尚未開始的回合放置），你在這些回合開始時，領取該格上的小麥。",
        en="Place 1 grain each on the remaining spaces for rounds 5, 8, 11, and 14. At the start of these rounds, you get the grain.",
    ),
    "B068": CardText(
        zh="此卡視為1塊農田，你只能在其上種植蔬菜。",
        en="This card is a field that can only grow vegetables.",
    ),
    "B074": CardText(
        zh="在接下來的每個偶數回合行動格上各放1根木頭，你在這些回合開始時，領取該格上的木頭。",
        en="Place 1 wood on each remaining even-numbered round space. At the start of these rounds, you get the wood.",
    ),
    "B077": CardText(
        zh="你每次使用「臨時工」行動格時，便額外獲得3塊磚頭。",
        en='Each time you use the "Day Laborer" action space, you also get 3 clay.',
    ),
    "B080": CardText(
        zh="在任何時候，你可用2/3/4塊磚頭換取1/2/3塊石頭。",
        en="At any time, you can exchange 2/3/4 clay for 1/2/3 stone.",
    ),
    "B084": CardText(
        zh="在接下來的2個回合行動格上各放1頭豬，你在這些回合開始時，領取該格上的豬。",
        en="Place 1 wild boar on each of the 2 round spaces. At the start of these rounds, you get the wild boar.",
    ),
    "B087": CardText(
        zh="你每次使用「臨時工」行動格時，可以擴建剛好一個房間或翻修房舍（仍須支付對應費用）。",
        en='Each time you use the "Day Laborer" action space, you can also either build exactly 1 room or renovate your house. Either way, you have to pay the cost.',
    ),
    "B089": CardText(
        zh="當你打出此卡時，立即獲得1根木頭。一旦你住在石屋，每回合開始時，可以支付1根木頭來建設剛好1棟馬廄。",
        en="When you play this card, you immediately get 1 wood. Once you live in a stone house, at the start of each round, you can build exactly 1 stable for 1 wood.",
    ),
    "B091": CardText(
        zh="你每次使用「臨時工」行動格時，可以額外犁1塊田。",
        en='Each time you use the "Day Laborer" action space, you can also plow 1 field.',
    ),
    "B095": CardText(
        zh="你每次購買一張主要發展卡時，可以減少石頭的費用，減少的數量等於你已擴建的房間數量（你起始的2個房間不計入）。",
        en="Each time you build a major improvement, reduce the stone cost by the number of rooms you have built onto you initial house.",
    ),
    "B097": CardText(
        zh="一旦你住在石屋，每回合開始時，可以支付1份食物作為職業卡費用來打出一張職業卡，或支付1張次要發展卡上的費用來打出該卡。",
        en="Once you live in a stone house, at the start of each round, you can play an occupation for an occupation cost of 1 food, or a minor improvement (by paying its cost).",
    ),
    "B098": CardText(
        zh="遊戲結束計分時，你每有一個圈地，其上有至少1隻動物且尚可容納3隻以上動物，獲得1分紅利分數。",
        en="During the scoring, you get 1 bonus point for each pasture containing at least 1 animal while having unused capacity for at least three more animals.",
    ),
    "B099": CardText(
        zh="遊戲結束計分時，你在此卡之後打出的每一張職業卡，都讓你獲得1分紅利分數。",
        en="During scoring, you get 1 bonus point for each occupation played after this one.",
    ),
    "B102": CardText(
        zh="在1/2/3/4人遊戲中，當你打出此卡時，立即獲得2份小麥/3塊磚頭/2綑蘆葦/2隻羊。",
        en="When you play this card in a 1-/2-/3-/4- player game, you immediately get 2 grain/3 clay/2 reed/2 sheep.",
    ),
    "B104": CardText(
        zh="你可以在任何時候將在你農莊中的1隻羊轉換成1頭野豬、1份蔬菜或1顆石頭。",
        en="At any time, you can exchange 1 sheep for either 1 wild boar, 1 vegetable, or 1 stone.",
    ),
    "B107": CardText(
        zh="一旦你住在石屋，在接下來的每個回合行動格中各放3份食物。你在這些回合開始時，領取該格上的食物。",
        en="Once you live in a stone house, place 3 food on each remaining round space. At the start of these rounds, you get the food.",
    ),
    "B108": CardText(
        zh="你每次使用一個木頭累積行動格時，可額外執行一次「烤麵包」行動。",
        en='Each time you use a wood accumulation space, you get an additional "Bake Bread" action.',
    ),
    "B109": CardText(
        zh="在打出此卡後，每次你打出一張職業卡前，可以立即支付1根木頭，來獲得等同你面前職業卡張數的食物。",
        en="Immediately before playing each occupation after this one, you can pay 1 wood total to get 1 food for each occupation you have in front of you.",
    ),
    "B114": CardText(
        zh="每回合開始時，若你有至少3個房間但只有2位家庭成員，獲得1份食物和1份作物（小麥或蔬菜）。",
        en="At the start of each round, if you have at least 3 rooms but only 2 people, you get 1 food and 1 crop of your choice (grain or vegetable)",
    ),
    "B118": CardText(
        zh="每回合開始時，若你有剛好2個房間，則獲得1根木頭。",
        en="As long as you live in a house with exactly 2 rooms, at the start of each round, you get 1 wood.",
    ),
    "B121": CardText(
        zh="你每次使用「3根木頭」或「1綑蘆葦」累積行動格時，額外獲得1塊磚頭。3人以上遊戲時，使用「1塊磚頭」累積行動格亦能額外獲得1塊磚頭。",
        en='Each time you use the "Forest" or "Reed Bank" accumulation space, you also get 1 clay. In games with 3 or more players, this also applies to the "Clay Pit".',
    ),
    "B123": CardText(
        zh="當你打出此卡時，可以立即支付1份食物，來獲得等同你房間數量的石頭。",
        en="When you play this card, you can immediately pay 1 food to get 1 stone for each room you have.",
    ),
    "B126": CardText(
        zh="當你擴建房舍時，每擴建一個房間，僅須支付3份對應的建築資源和2綑蘆葦（例如：擴建一間木造房間，僅須3根木頭與2綑蘆葦）。",
        en="Every new room only costs you 3 of the appropriate building resource and 2 reed (e.g. if you live in a wooden house, 3 wood and 2 reed).",
    ),
    "B136": CardText(
        zh="若遊戲尚有1/3/6/9個回合未開始進行，你立即獲得1/2/3/4根木頭。遊戲結束計分時，有最多房間的每一位玩家獲得3分紅利分數。",
        en="If there are still 1/3/6/9 complete rounds left to play, you immediately get 1/2/3/4 wood. During scoring, each player with the most rooms gets 3 bonus points.",
    ),
    "B142": CardText(
        zh="你每次使用「小麥種子」行動格時，額外獲得1份蔬菜。",
        en='Each time you use the "Grain Seeds" action space, you also get 1 vegetable.',
    ),
    "B145": CardText(
        zh="你每次翻修房舍或擴建一個房間時，可以支付1根木頭來替代1或2綑蘆葦的費用。",
        en="Each time you renovate or build a room, you can replace the required 1 or 2 reed with a total of 1 wood.",
    ),
    "B156": CardText(
        zh="你每次使用「建材市場」行動格時，可以額外獲得1塊磚頭或1份小麥。",
        en='Each time you use the "resource Market" action space, you also get your choice of 1 clay or 1 grain.',
    ),
    "B163": CardText(
        zh="一旦你是唯一一位只有2個房間的玩家，立即獲得3根木頭、2塊磚頭、1綑蘆葦與1塊石頭（僅獲得一次）。",
        en="Once you are the only player to live in a house with only 2 rooms, you immediately get 3 wood, 2 clay, 1 reed, and 1 stone (only once).",
    ),
    "B164": CardText(
        zh="將目前的回合數加上2、5、8與10，在這些回合行動格中各放1隻羊。你在這些回合開始時，領取該格上的羊。",
        en="Add 2, 5, 8, and 10 to the current round and place 1 sheep on each corresponding round space. At the start of these rounds, you get the sheep.",
    ),
    "B166": CardText(
        zh="你每次使用「小麥種子」行動格時，可以支付1份食物來換取1頭牛。",
        en='Each time you use the "Grain Seeds" action space, you can also buy 1 cattle for 1 food.',
    ),
}
