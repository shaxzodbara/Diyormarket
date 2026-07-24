import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State


from database import (
    init_db,
    seed_data,
    get_categories,
    get_products,
    get_product
)


from admin import router as admin_router



# ==========================
# SETTINGS
# ==========================

BOT_TOKEN = "8722198857:AAHchSZR1iuyWYfU0Xr12dASCdzd_7uK47M"


ADMIN_CHAT_ID = 5220595743




logging.basicConfig(
    level=logging.INFO
)



bot = Bot(
    token=BOT_TOKEN
)



dp = Dispatcher(
    storage=MemoryStorage()
)



# admin ulash

dp.include_router(
    admin_router
)





# ==========================
# ORDER FSM
# ==========================


class OrderState(StatesGroup):

    name = State()

    phone = State()

    address = State()






# ==========================
# KEYBOARDS
# ==========================


def category_keyboard():


    buttons=[]


    for c in get_categories():

        buttons.append(
            [
                InlineKeyboardButton(
                    text=c[1],
                    callback_data=f"client_cat_{c[0]}"
                )
            ]
        )


    buttons.append(

        [
            InlineKeyboardButton(

                text="🛒 Savat",

                callback_data="client_cart"

            )
        ]

    )


    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )






def product_keyboard(category_id):


    buttons=[]


    for p in get_products(category_id):

        buttons.append(

            [

                InlineKeyboardButton(

                    text=f"{p[2]} - {p[3]} so'm",

                    callback_data=f"client_product_{p[0]}"

                )

            ]

        )



    buttons.append(

        [

            InlineKeyboardButton(

                text="🔙 Orqaga",

                callback_data="client_home"

            )

        ]

    )


    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )








# ==========================
# START
# ==========================


@dp.message(
    Command("start")
)
async def start(
        message:Message,
        state:FSMContext
):


    await state.clear()


    await state.update_data(
        cart={}
    )



    await message.answer(

        "🛒 Supermarket bot\n\n"
        "Kategoriya tanlang:",

        reply_markup=category_keyboard()

    )








# ==========================
# CATEGORY
# ==========================


@dp.callback_query(
    F.data.startswith("client_cat_")
)
async def show_products(
        callback:CallbackQuery
):


    cid=int(
        callback.data.split("_")[-1]
    )



    await callback.message.edit_text(

        "🛒 Mahsulotlar:",

        reply_markup=product_keyboard(cid)

    )


    await callback.answer()







# ==========================
# PRODUCT
# ==========================


@dp.callback_query(
    F.data.startswith("client_product_")
)
async def show_product(
        callback:CallbackQuery
):


    pid=int(

        callback.data.split("_")[-1]

    )


    product=get_product(pid)



    if not product:

        return



    text=(

        f"🛒 {product[2]}\n\n"

        f"💰 Narxi: {product[3]} so'm"

    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="➖",
                    callback_data=f"minus_{pid}"
                ),
                InlineKeyboardButton(
                    text="1 dona",
                    callback_data="none"
                ),
                InlineKeyboardButton(
                    text="➕",
                    callback_data=f"plus_{pid}"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🛒 Savatga qo'shish",
                    callback_data=f"client_add_{pid}_1"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🛒 Savat",
                    callback_data="client_cart"
                )
            ]
        ]
    )


    if product[1]:


        await callback.message.answer_photo(

            product[1],

            caption=text,

            reply_markup=keyboard

        )


    else:


        await callback.message.answer(

            text,

            reply_markup=keyboard

        )



    await callback.answer()







# ==========================
# ADD CART
# ==========================


@dp.callback_query(F.data.startswith("client_add_"))
async def add_cart(callback: CallbackQuery, state: FSMContext):

    _, _, pid, qty = callback.data.split("_")

    pid = int(pid)
    qty = int(qty)

    data = await state.get_data()

    cart = data.get("cart", {})

    cart[str(pid)] = cart.get(str(pid), 0) + qty

    await state.update_data(cart=cart)

    await callback.answer(f"✅ {qty} dona savatga qo'shildi")






# ==========================
# CART
# ==========================


@dp.callback_query(
    F.data=="client_cart"
)
async def show_cart(
        callback:CallbackQuery,
        state:FSMContext
):


    data=await state.get_data()


    cart=data.get(
        "cart",
        {}
    )



    if not cart:


        await callback.message.answer(
            "🛒 Savat bo'sh"
        )

        return



    text="🛒 Savat:\n\n"


    total=0



    for pid,qty in cart.items():

        p=get_product(
            int(pid)
        )


        if p:

            summa=p[3]*qty

            total+=summa


            text += (
                f"{p[2]} x {qty} "
                f"= {summa} so'm\n"
            )



    text += (
        f"\n💰 Jami: {total} so'm"
    )



    kb=InlineKeyboardMarkup(
        inline_keyboard=[

            [

                InlineKeyboardButton(

                    text="📦 Buyurtma berish",

                    callback_data="client_order"

                )

            ]

        ]
    )



    await callback.message.answer(

        text,

        reply_markup=kb

    )








# ==========================
# HOME
# ==========================


@dp.callback_query(
    F.data=="client_home"
)
async def home(
        callback:CallbackQuery
):


    await callback.message.answer(

        "📂 Kategoriyalar:",

        reply_markup=category_keyboard()

    )



product_qty = {}

@dp.callback_query(F.data.startswith("plus_"))
async def plus(callback: CallbackQuery):

    pid = int(callback.data.split("_")[1])

    qty = product_qty.get(pid, 1)
    qty += 1

    product_qty[pid] = qty

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➖", callback_data=f"minus_{pid}"),
                InlineKeyboardButton(text=f"{qty} dona", callback_data="none"),
                InlineKeyboardButton(text="➕", callback_data=f"plus_{pid}")
            ],
            [
                InlineKeyboardButton(
                    text="🛒 Savatga qo'shish",
                    callback_data=f"client_add_{pid}_{qty}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🛒 Savat",
                    callback_data="client_cart"
                )
            ]
        ]
    )

    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data.startswith("minus_"))
async def minus(callback: CallbackQuery):

    pid = int(callback.data.split("_")[1])

    qty = product_qty.get(pid, 1)

    if qty > 1:
        qty -= 1

    product_qty[pid] = qty

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➖", callback_data=f"minus_{pid}"),
                InlineKeyboardButton(text=f"{qty} dona", callback_data="none"),
                InlineKeyboardButton(text="➕", callback_data=f"plus_{pid}")
            ],
            [
                InlineKeyboardButton(
                    text="🛒 Savatga qo'shish",
                    callback_data=f"client_add_{pid}_{qty}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🛒 Savat",
                    callback_data="client_cart"
                )
            ]
        ]
    )

    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer()

# ==========================
# ORDER
# ==========================


@dp.callback_query(
    F.data=="client_order"
)
async def order_start(
        callback:CallbackQuery,
        state:FSMContext
):


    await state.set_state(
        OrderState.name
    )


    await callback.message.answer(
        "👤 Ism familiya:"
    )






@dp.message(
    OrderState.name
)
async def order_name(
        message:Message,
        state:FSMContext
):


    await state.update_data(
        name=message.text
    )


    await state.set_state(
        OrderState.phone
    )


    await message.answer(
        "📞 Telefon:"
    )






@dp.message(
    OrderState.phone
)
async def order_phone(
        message:Message,
        state:FSMContext
):


    await state.update_data(
        phone=message.text
    )


    await state.set_state(
        OrderState.address
    )


    await message.answer(
        "📍 Manzil:"
    )







@dp.message(
    OrderState.address
)
async def order_address(
        message:Message,
        state:FSMContext
):


    data=await state.get_data()



    text=(

        "🆕 YANGI BUYURTMA\n\n"

        f"👤 {data['name']}\n"

        f"📞 {data['phone']}\n"

        f"📍 {message.text}\n\n"

        "🛒 Mahsulotlar:\n"

    )



    total=0



    for pid,qty in data["cart"].items():


        p=get_product(
            int(pid)
        )


        if p:

            total += p[3]*qty


            text += (
                f"{p[2]} x {qty}\n"
            )



    text += (
        f"\n💰 Jami: {total} so'm"
    )



    await bot.send_message(

        ADMIN_CHAT_ID,

        text

    )

    await state.clear()

    start_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🏠 Bosh menyu",
                    callback_data="client_home"
                )
            ]
        ]
    )

    await message.answer(
        "✅ Buyurtmangiz muvaffaqiyatli qabul qilindi!\n\n"
        "Yana buyurtma bermoqchi bo'lsangiz, quyidagi tugmani bosing.",
        reply_markup=start_keyboard
    )






# ==========================
# RUN
# ==========================


async def main():


    init_db()

    seed_data()


    print(
        "BOT ISHGA TUSHDI"
    )


    await dp.start_polling(
        bot
    )





if __name__=="__main__":

    asyncio.run(main())
