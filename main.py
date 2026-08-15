from pathlib import Path
import json
import random


class cafe:
    database = "cafe.json"
    data = []

    try:
        if Path(database).exists():
            with open(database, "r") as fs:
                data = json.loads(fs.read())
    except Exception as err:
        print(f"an error occured {err} try again")

    @staticmethod
    def __generate_orderno():
        return random.randint(1000, 9999)

    @classmethod
    def __update(cls):
        with open(cls.database, "w") as fs:
            fs.write(json.dumps(cls.data, indent=4))

    def add_item(self):
        info = {
            "item name": input("enter item name--"),
            "price": int(input("enter item price--")),
            "item no": cafe.__generate_orderno()
        }

        cafe.data.append(info)
        cafe.__update()

        print("item added successfully")
        print(f"your item no is {info['item no']}")

    def show_menu(self):
        print("\n---------- CAFE MENU ----------")

        if cafe.data:
            for i in cafe.data:
                if "item name" in i:
                    print(
                        f"item no : {i['item no']} | "
                        f"{i['item name']} | "
                        f"price : {i['price']} rs"
                    )
        else:
            print("menu is empty")

    def take_order(self):
        customer = input("enter customer name--")
        order = []

        while True:
            self.show_menu()

            choice = input(
                "enter item no you want to order "
                "(enter 0 to finish)--"
            )#1864

            if choice == "0":
                break

            user = [
                i for i in cafe.data
                if str(i["item no"]) == choice and "item name" in i
                
            ]

            if user:
                quantity = int(input("enter quantity--"))

                if quantity > 0:
                    order.append({
                        "item name": user[0]["item name"],
                        "price": user[0]["price"],
                        "quantity": quantity
                    })

                    print("item added to order")
                else:
                    print("quantity should be greater than 0")

            else:
                print("invalid item no")

        if order:
            info = {
                "order no": cafe.__generate_orderno(),
                "customer": customer,
                "order": order
            }

            cafe.data.append(info)
            cafe.__update()

            print("order placed successfully")
            print(f"your order no is {info['order no']}")

        else:
            print("you have not ordered anything")

    def generate_bill(self):
        order_no = input("tell your order no--")

        user = [
            i for i in cafe.data
            if "order no" in i
            and str(i["order no"]) == order_no
        ]

        if user:
            total = 0

            print("\n---------- BILL ----------")
            print(f"customer name : {user[0]['customer']}")

            for i in user[0]["order"]:
                money = i["price"] * i["quantity"]
                total += money

                print(
                    f"{i['item name']} x {i['quantity']} "
                    f"= {money} rs"
                )

            print("--------------------------")
            print(f"total bill : {total} rs")
            print("--------------------------")

        else:
            print("invalid order no")

    def update_item(self):
        item_no = input("tell your item no--")

        user = [
            i for i in cafe.data
            if "item name" in i
            and str(i["item no"]) == item_no
        ]

        if user:
            print("press 1 for updating item name")
            print("press 2 for updating price")

            check = int(input("tell your response--"))

            if check == 1:
                user[0]["item name"] = input(
                    "enter your new item name--"
                )
                print("item name updated successfully")
                cafe.__update()

            elif check == 2:
                user[0]["price"] = int(
                    input("enter your new price--")
                )
                print("price updated successfully")
                cafe.__update()

            else:
                print("invalid response")

        else:
            print("invalid item no")

    def delete_item(self):
        item_no = input("tell your item no--")

        user = [
            i for i in cafe.data
            if "item name" in i
            and str(i["item no"]) == item_no
        ]

        if user:
            cafe.data.remove(user[0])
            cafe.__update()

            print("item deleted successfully")

        else:
            print("invalid item no")


print("press 1 for adding item")
print("press 2 for showing menu")
print("press 3 for taking order")
print("press 4 for generating bill")
print("press 5 for updating item")
print("press 6 for deleting item")
print("press 0 for exit")

while True:

    check = int(input("tell your response--"))

    obj = cafe()

    if check == 1:
        obj.add_item()

    if check == 2:
        obj.show_menu()

    if check == 3:
        obj.take_order()

    if check == 4:
        obj.generate_bill()

    if check == 5:
        obj.update_item()

    if check == 6:
        obj.delete_item()

    if check == 0:
        print("thanks for visiting")
        break