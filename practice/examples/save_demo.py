import json

try:
    with open("my_pet.json", "r", encoding="utf-8") as file:
        pet = json.load(file)
    print("找到了上次的存档")
except FileNotFoundError:
    pet = {"name": "小芽", "energy": 50}
    print("第一次运行，没有存档，使用默认状态")
except json.JSONDecodeError:
    pet = {"name": "小芽", "energy": 50}
    print("存档损坏，使用默认状态")

print("休息前的体力：", pet["energy"])
pet["energy"] = min(100, pet["energy"] + 10)

with open("my_pet.json", "w", encoding="utf-8") as file:
    json.dump(pet, file, ensure_ascii=False, indent=2)

print("休息后的体力：", pet["energy"])
print("已经保存到 my_pet.json")
