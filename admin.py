from aiogram import Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State


from database import (
    add_category,
    get_categories,
    update_category,
    delete_category,

    add_product,
    get_all_products,
    update_product,
    delete_product
)


router = Router()



ADMIN_ID = 5220595743



# ==========================
# FSM
# ==========================

class AdminState(StatesGroup):

    category_add = State()

    category_edit = State()


    product_category = State()

    product_photo = State()

    product_name = State()

    product_price = State()



    edit_product_photo = State()

    edit_product_name = State()

    edit_product_price = State()



# ==========================
# ADMIN CHECK
# ==========================

def check_admin(user_id):

    return user_id == ADMIN_ID



def check_admin_1(user_id):

    return user_id == ADMIN_ID
# ==========================
# ADMIN MENU
# ==========================


@router.message(F.text == "/admin")
async def admin_start(message: Message):


    if not check_admin(message.from_user.id):

        await message.answer(
            "❌ Siz admin emassiz"
        )

        return



    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[

            [
                InlineKeyboardButton(
                    text="➕ Kategoriya qo'shish",
                    callback_data="a_cat_add"
                )
            ],

            [
                InlineKeyboardButton(
                    text="✏️ Kategoriya edit",
                    callback_data="a_cat_edit"
                )
            ],

            [
                InlineKeyboardButton(
                    text="❌ Kategoriya o'chirish",
                    callback_data="a_cat_del"
                )
            ],


            [
                InlineKeyboardButton(
                    text="➕ Mahsulot qo'shish",
                    callback_data="a_prod_add"
                )
            ],


            [
                InlineKeyboardButton(
                    text="✏️ Mahsulot edit",
                    callback_data="a_prod_edit"
                )
            ],


            [
                InlineKeyboardButton(
                    text="❌ Mahsulot o'chirish",
                    callback_data="a_prod_del"
                )
            ]

        ]
    )


    await message.answer(
        "🔐 ADMIN PANEL",
        reply_markup=keyboard
    )






# ==========================
# CATEGORY ADD
# ==========================


@router.callback_query(
    F.data=="a_cat_add"
)
async def cat_add_start(
        callback:CallbackQuery,
        state:FSMContext
):


    await state.set_state(
        AdminState.category_add
    )


    await callback.message.answer(
        "📂 Kategoriya nomini yozing:"
    )





@router.message(
    AdminState.category_add
)
async def cat_add_save(
        message:Message,
        state:FSMContext
):


    add_category(
        message.text
    )


    await state.clear()


    await message.answer(
        "✅ Kategoriya qo'shildi"
    )






# ==========================
# CATEGORY EDIT
# ==========================


@router.callback_query(
    F.data=="a_cat_edit"
)
async def cat_edit_menu(
        callback:CallbackQuery
):


    buttons=[]


    for c in get_categories():

        buttons.append(
            [
                InlineKeyboardButton(
                    text=c[1],
                    callback_data=f"cat_edit_{c[0]}"
                )
            ]
        )


    await callback.message.answer(
        "Kategoriya tanlang:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=buttons
        )
    )





@router.callback_query(
    F.data.startswith("cat_edit_")
)
async def cat_edit_start(
        callback:CallbackQuery,
        state:FSMContext
):


    cid=int(
        callback.data.split("_")[-1]
    )


    await state.update_data(
        cid=cid
    )


    await state.set_state(
        AdminState.category_edit
    )


    await callback.message.answer(
        "Yangi kategoriya nomi:"
    )





@router.message(
    AdminState.category_edit
)
async def cat_edit_save(
        message:Message,
        state:FSMContext
):


    data=await state.get_data()


    update_category(
        data["cid"],
        message.text
    )


    await state.clear()


    await message.answer(
        "✅ Kategoriya yangilandi"
    )






# ==========================
# CATEGORY DELETE
# ==========================


@router.callback_query(
    F.data=="a_cat_del"
)
async def cat_delete_menu(
        callback:CallbackQuery
):


    buttons=[]


    for c in get_categories():

        buttons.append(

            [
                InlineKeyboardButton(
                    text=c[1],
                    callback_data=f"cat_delete_{c[0]}"
                )
            ]

        )


    await callback.message.answer(
        "O'chiriladigan kategoriya:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=buttons
        )
    )





@router.callback_query(
    F.data.startswith("cat_delete_")
)
async def cat_delete(
        callback:CallbackQuery
):


    cid=int(
        callback.data.split("_")[-1]
    )


    delete_category(cid)


    await callback.message.answer(
        "✅ Kategoriya o'chirildi"
    )







# ==========================
# PRODUCT ADD
# ==========================


@router.callback_query(
    F.data=="a_prod_add"
)
async def prod_add_start(
        callback:CallbackQuery,
        state:FSMContext
):


    buttons=[]


    for c in get_categories():

        buttons.append(

            [
                InlineKeyboardButton(
                    text=c[1],
                    callback_data=f"prod_cat_{c[0]}"
                )
            ]

        )



    await callback.message.answer(
        "Kategoriya tanlang:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=buttons
        )
    )


    await state.set_state(
        AdminState.product_category
    )






@router.callback_query(
    F.data.startswith("prod_cat_")
)
async def prod_category(
        callback:CallbackQuery,
        state:FSMContext
):


    cid=int(
        callback.data.split("_")[-1]
    )


    await state.update_data(
        category_id=cid
    )


    await state.set_state(
        AdminState.product_photo
    )


    await callback.message.answer(
        "📸 Mahsulot rasmini yuboring:"
    )






@router.message(
    AdminState.product_photo
)
async def prod_photo(
        message:Message,
        state:FSMContext
):


    await state.update_data(
        photo=message.photo[-1].file_id
    )


    await state.set_state(
        AdminState.product_name
    )


    await message.answer(
        "Mahsulot nomi:"
    )






@router.message(
    AdminState.product_name
)
async def prod_name(
        message:Message,
        state:FSMContext
):


    await state.update_data(
        name=message.text
    )


    await state.set_state(
        AdminState.product_price
    )


    await message.answer(
        "Narxi:"
    )






@router.message(
    AdminState.product_price
)
async def handler_product_price(
        message:Message,
        state:FSMContext
):


    data=await state.get_data()


    add_product(

        data["category_id"],

        data["photo"],

        data["name"],

        int(message.text)

    )


    await state.clear()


    await message.answer(
        "✅ Mahsulot qo'shildi"
    )
# ==========================
# PRODUCT EDIT
# ==========================


@router.callback_query(
    F.data == "a_prod_edit"
)
async def product_edit_menu(
        callback: CallbackQuery
):


    products = get_all_products()


    buttons = []


    for p in products:

        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"{p[2]} - {p[3]} so'm",
                    callback_data=f"prod_edit_{p[0]}"
                )
            ]
        )


    await callback.message.answer(
        "✏️ Tahrirlanadigan mahsulot:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=buttons
        )
    )





@router.callback_query(
    F.data.startswith("prod_edit_")
)
async def product_edit_start(
        callback: CallbackQuery,
        state: FSMContext
):


    pid = int(
        callback.data.split("_")[-1]
    )


    await state.update_data(
        product_id=pid
    )


    await state.set_state(
        AdminState.edit_product_photo
    )


    await callback.message.answer(
        "📸 Yangi rasm yuboring.\n"
        "Rasmni o'zgartirmasangiz /skip yozing"
    )





# ==========================
# EDIT PHOTO
# ==========================


@router.message(
    AdminState.edit_product_photo
)
async def edit_product_photo(
        message: Message,
        state: FSMContext
):


    if message.text == "/skip":

        await state.update_data(
            photo=None
        )


    elif message.photo:

        await state.update_data(
            photo=message.photo[-1].file_id
        )


    else:

        await message.answer(
            "Rasm yuboring yoki /skip yozing"
        )

        return



    await state.set_state(
        AdminState.edit_product_name
    )


    await message.answer(
        "📝 Yangi mahsulot nomi:"
    )







# ==========================
# EDIT NAME
# ==========================


@router.message(
    AdminState.edit_product_name
)
async def edit_product_name(
        message: Message,
        state: FSMContext
):


    await state.update_data(
        name=message.text
    )


    await state.set_state(
        AdminState.edit_product_price
    )


    await message.answer(
        "💰 Yangi narx:"
    )







# ==========================
# EDIT SAVE
# ==========================


@router.message(
    AdminState.edit_product_price
)
async def edit_product_save(
        message: Message,
        state: FSMContext
):


    if not message.text.isdigit():

        await message.answer(
            "❌ Narx faqat raqam bo'lishi kerak"
        )

        return



    data = await state.get_data()


    product_id = data["product_id"]



    # eski rasmni saqlash

    old_photo = None


    for p in get_all_products():

        if p[0] == product_id:

            old_photo = p[1]

            break



    new_photo = data.get(
        "photo"
    )


    if new_photo is None:

        new_photo = old_photo




    update_product(

        product_id,

        new_photo,

        data["name"],

        int(message.text)

    )


    await state.clear()


    await message.answer(
        "✅ Mahsulot yangilandi"
    )






# ==========================
# PRODUCT DELETE
# ==========================


@router.callback_query(
    F.data == "a_prod_del"
)
async def product_delete_menu(
        callback: CallbackQuery
):


    buttons=[]


    for p in get_all_products():

        buttons.append(

            [
                InlineKeyboardButton(

                    text=f"{p[2]}",

                    callback_data=f"prod_delete_{p[0]}"

                )
            ]

        )



    await callback.message.answer(

        "❌ O'chiriladigan mahsulot:",

        reply_markup=InlineKeyboardMarkup(

            inline_keyboard=buttons

        )

    )






@router.callback_query(
    F.data.startswith("prod_delete_")
)
async def product_delete(
        callback: CallbackQuery
):


    pid=int(

        callback.data.split("_")[-1]

    )


    delete_product(pid)



    await callback.message.answer(

        "✅ Mahsulot o'chirildi"

    )
