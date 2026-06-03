import discord
from discord.ext import commands, tasks
from discord import app_commands
from discord.ui import View, Button
from dotenv import load_dotenv
import os
import json
import random
from datetime import datetime, timedelta
import asyncio

# ESTAS SON LAS LIBRERÍAS QUE TE FALTAN
from flask import Flask
from threading import Thread

# Ahora sí, el código de Flask funcionará:
app = Flask('')

@app.route('/')
def home():
    return "El bot está activo y funcionando!"

def run():
    app.run(host='0.0.0.0', port=10000)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ... resto de tu código

# =========================
# CONFIGURACIÓN DE ENTORNO
# =========================
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

GUILD_ID = 1510858704067498054      # ID de tu servidor

# =========================
# INTENTS
# =========================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

# =========================
# ARCHIVOS JSON Y CONFIGS REALS
# =========================
ECONOMY_FILE = "data/economy.json"
DAILY_FILE = "data/daily.json"
TITLES_FILE = "data/titles.json"
AURA_FILE = "data/aura.json"
XP_FILE = "data/xp.json"
INVENTORY_FILE = "data/inventory.json"
MUTED_USERS_FILE = "data/muted_users.json"
VIRUS_USERS_FILE = "data/virus_users.json"
SMOKE_USERS_FILE = "data/smoke_users.json"

RANK_CHANNEL_ID = 1511086115564687640      # Canal del TOP automático
ID_CANAL_NOMBRES = 1511027883148054599     # Canal para cambiar nombres escribiendo
ID_ROL_COLOR = 1511342275811213332         # Rol Arcoíris

MAX_BOOSTER_ROLE_ID = 1511094238564323328
SERVER_BOOSTER_ROLE_ID = 1511425391489712349

# IDs Reales de tus nuevos Roles de la Tienda
ROL_ADDICT_ID = 1511443772981117078
ROL_MAGNATE_ID = 1511443792228782090
ROL_VIAJERO_ID = 1511443942728663120

COLORES = [
    0xFF0000, 0x00FF00, 0x0000FF, 
    0xFFFF00, 0xFF00FF, 0x00FFFF
]
indice_color = 0

# =========================
# FUNCIONES UTILS JSON
# =========================
def load_json(file):
    try:
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_json(file, data):
    os.makedirs(os.path.dirname(file), exist_ok=True)
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

# =========================
# EVENTO ON_READY
# =========================
@bot.event
async def on_ready():
    print(f"¡Bot conectado exitosamente como {bot.user.name}!")

    try:
        guild = discord.Object(id=GUILD_ID)
        bot.tree.copy_global_to(guild=guild)
        await bot.tree.sync(guild=guild)
        print("Slash commands (/) sincronizados correctamente.")
    except Exception as e:
        print(f"Error al sincronizar comandos: {e}")

    # Inicialización segura de bucles automáticos
    if not update_panel.is_running():
        update_panel.start()
    if not check_item_expirations.is_running():
        check_item_expirations.start()
    if not cambiar_color_loop.is_running():
        cambiar_color_loop.start()

# ============================================
# ESTRATEGIA: MONEDAS AUTOMÁTICAS AL UNIRSE
# ============================================
@bot.event
async def on_member_join(member):
    # Cuando un usuario nuevo entra al servidor, le regalamos 100 DomCoins de bienvenida
    economy = load_json(ECONOMY_FILE)
    user_id = str(member.id)
    
    if user_id not in economy:
        economy[user_id] = 100  # Saldo inicial de bienvenida
        save_json(ECONOMY_FILE, economy)
        print(f"💰 Se han asignado 100 DomCoins iniciales a {member.name} por unirse al servidor.")

# =========================
# TAREA: ROL ARCOÍRIS (29 SEG)
# =========================
@tasks.loop(seconds=29)
async def cambiar_color_loop():
    global indice_color
    guild = bot.get_guild(GUILD_ID)
    if not guild:
        return

    rol = guild.get_role(ID_ROL_COLOR)
    if not rol:
        return

    try:
        await rol.edit(color=discord.Color(COLORES[indice_color]))
        indice_color = (indice_color + 1) % len(COLORES)
    except discord.errors.HTTPException as e:
        if e.status == 429:
            await asyncio.sleep(30)
    except Exception:
        pass

# =========================
# COMANDO: /BALANCE
# =========================
@bot.tree.command(
    name="balance",
    description="Ver tus DomCoins",
    guild=discord.Object(id=GUILD_ID)
)
async def balance(interaction: discord.Interaction):
    economy = load_json(ECONOMY_FILE)
    user_id = str(interaction.user.id)

    if user_id not in economy:
        economy[user_id] = 5  # Si no existe, se le ponen las 5 mínimas de protección
        save_json(ECONOMY_FILE, economy)

    embed = discord.Embed(
        title="💰 Balance",
        description=f"Tienes **{economy[user_id]:,} DomCoins**",
        color=discord.Color.gold()
    )
    embed.set_thumbnail(url=interaction.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

# =========================
# COMANDO: /TITULO (BOOSTERS)
# =========================
@bot.tree.command(
    name="titulo",
    description="Establece tu título personalizado",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(titulo="Tu título personalizado")
async def titulo(interaction: discord.Interaction, titulo: str):
    role_max = interaction.guild.get_role(MAX_BOOSTER_ROLE_ID)
    role_server = interaction.guild.get_role(SERVER_BOOSTER_ROLE_ID)

    if role_max not in interaction.user.roles and role_server not in interaction.user.roles:
        embed = discord.Embed(
            title="💎 Comando Exclusivo",
            description="Debes ser **Server Booster** o **Max Booster** para usar este comando.",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    titles = load_json(TITLES_FILE)
    titles[str(interaction.user.id)] = titulo
    save_json(TITLES_FILE, titles)

    embed = discord.Embed(
        title="🏆 Título actualizado",
        description=f"Tu nuevo título en el perfil es:\n**{titulo}**",
        color=discord.Color.gold()
    )
    await interaction.response.send_message(embed=embed)

# =========================
# COMANDO: /PERFIL
# =========================
@bot.tree.command(
    name="perfil",
    description="Ver tu perfil",
    guild=discord.Object(id=GUILD_ID)
)
async def perfil(interaction: discord.Interaction):
    economy = load_json(ECONOMY_FILE)
    titles = load_json(TITLES_FILE)
    user_id = str(interaction.user.id)

    monedas = economy.get(user_id, 5)
    titulo_usuario = titles.get(user_id, "Sin título")

    embed = discord.Embed(
        title="👤 Perfil",
        color=discord.Color.blurple()
    )
    embed.set_thumbnail(url=interaction.user.display_avatar.url)
    embed.add_field(name="🏆 Título", value=titulo_usuario, inline=False)
    embed.add_field(name="💰 DomCoins", value=f"{monedas:,}", inline=False)
    await interaction.response.send_message(embed=embed)

# =========================
# COMANDO: /MOCHILA
# =========================
@bot.tree.command(
    name="mochila",
    description="Revisa los objetos especiales y consumibles que tienes guardados",
    guild=discord.Object(id=GUILD_ID)
)
async def mochila(interaction: discord.Interaction):
    inventory = load_json(INVENTORY_FILE)
    user_id = str(interaction.user.id)
    user_items = inventory.get(user_id, {})
    
    items_nombres = {
        "humo": "💨 Bomba de Humo",
        "silencio": "🤫 Carta de Silencio",
        "virus": "☣️ Virus del Chat",
        "espejo": "🔮 Espejo Inversor"
    }
    
    embed = discord.Embed(
        title="🎒 Tu Mochila de Objetos",
        description="Aquí tienes los ítems consumibles y defensas pasivas que has comprado en la tienda.",
        color=discord.Color.dark_purple()
    )
    embed.set_thumbnail(url=interaction.user.display_avatar.url)
    
    tiene_items = False
    for key, nombre_bonito in items_nombres.items():
        decay = user_items.get(key, 0)
        if decay > 0:
            embed.add_field(name=nombre_bonito, value=f"Cantidad: **x{decay}**", inline=True)
            tiene_items = True
            
    if not tiene_items:
        embed.description = "🎒 **Tu mochila está completamente vacía.**\n¡Pásate por la `/shop` para adquirir tus primeros ítems de troleo o defensa!"
        
    embed.set_footer(text="Usa los comandos /usar_... para activar tus consumibles")
    await interaction.response.send_message(embed=embed)

# ============================================
# COMANDO: /RANK 
# ============================================
@bot.tree.command(
    name="rank",
    description="Ver ranking de DomCoins",
    guild=discord.Object(id=GUILD_ID)
)
async def rank(interaction: discord.Interaction):
    await interaction.response.defer()
    economy = load_json(ECONOMY_FILE)
    top = sorted(economy.items(), key=lambda x: x[1], reverse=True)[:10]

    desc = ""
    for i, (user_id, coins) in enumerate(top, start=1):
        user = bot.get_user(int(user_id))
        if not user:
            try:
                user = await bot.fetch_user(int(user_id))
            except:
                user = None

        if user:
            desc += f"**{i}. {user.name}** — {coins:,} 💰\n"
        else:
            desc += f"**{i}. Usuario Desconocido ({user_id})** — {coins:,} 💰\n"

    embed = discord.Embed(
        title="🏆 TOP DOMCOINS",
        description=desc if desc else "No hay datos registrados.",
        color=discord.Color.gold()
    )
    await interaction.followup.send(embed=embed)

# ============================================
# CASINO CON PROTECCIÓN ANTI-BANCARROTA (MIN 5 COINS)
# ============================================
@bot.tree.command(
    name="slots",
    description="Apuesta tus monedas en la máquina tragaperras",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(apuesta="Cantidad de monedas a apostar")
async def slots(interaction: discord.Interaction, apuesta: int):
    if apuesta <= 0:
        return await interaction.response.send_message("❌ Ingresa una apuesta válida.", ephemeral=True)

    economy = load_json(ECONOMY_FILE)
    user_id = str(interaction.user.id)
    balance = economy.get(user_id, 5)

    if balance < apuesta:
        return await interaction.response.send_message("❌ No tienes suficientes DomCoins.", ephemeral=True)

    # REGLA ESTRATÉGICA: No permitir jugar si al perder se queda con menos de 5 monedas
    if (balance - apuesta) < 5:
        return await interaction.response.send_message("⚠️ Protección activada: No puedes realizar esta apuesta porque te quedarías con menos del mínimo seguro (5 DomCoins). ¡Cuida tus ahorros!", ephemeral=True)

    emojis = ["🍒", "🍋", "💎", "🍇", "🔔"]
    r1, r2, r3 = random.choice(emojis), random.choice(emojis), random.choice(emojis)

    if r1 == r2 == r3:
        ganancia = apuesta * 4
        economy[user_id] += ganancia
        resultado = f"🎁 ¡PREMIO MAYOR! Ganaste **{ganancia:,} DomCoins**"
        color = discord.Color.green()
    elif r1 == r2 or r2 == r3 or r1 == r3:
        ganancia = int(apuesta * 1.5)
        economy[user_id] += (ganancia - apuesta)
        resultado = f"✨ ¡Combinación parcial! Recuperas y ganas **{ganancia:,} DomCoins**"
        color = discord.Color.gold()
    else:
        economy[user_id] -= apuesta
        resultado = f"😭 Mala suerte. Perdiste **-{apuesta:,} DomCoins**"
        color = discord.Color.red()

    save_json(ECONOMY_FILE, economy)
    embed = discord.Embed(title="🎰 MÁQUINA TRAGAPERRAS", description=f"**[ {r1} | {r2} | {r3} ]**\n\n{resultado}", color=color)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(
    name="ruleta",
    description="Prueba tu suerte apostando en la ruleta",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(apuesta="Cantidad a apostar")
async def ruleta(interaction: discord.Interaction, apuesta: int):
    if apuesta <= 0:
        return await interaction.response.send_message("❌ Ingresa un valor correcto.", ephemeral=True)

    economy = load_json(ECONOMY_FILE)
    user_id = str(interaction.user.id)
    balance = economy.get(user_id, 5)

    if balance < apuesta:
        return await interaction.response.send_message("❌ Fondos insuficientes.", ephemeral=True)

    # REGLA ESTRATÉGICA: No permitir jugar si al perder se queda con menos de 5 monedas
    if (balance - apuesta) < 5:
        return await interaction.response.send_message("⚠️ Protección activada: No puedes realizar esta apuesta porque te quedarías con menos del mínimo seguro (5 DomCoins).", ephemeral=True)

    if random.random() < 0.48:  
        economy[user_id] += apuesta
        embed = discord.Embed(title="🎰 Ruleta de la Fortuna", description=f"🟢 ¡Acertaste! Ganaste **+{apuesta:,} DomCoins**", color=discord.Color.green())
    else:
        economy[user_id] -= apuesta
        embed = discord.Embed(title="🎰 Ruleta de la Fortuna", description=f"🔴 Perdiste **-{apuesta:,} DomCoins**", color=discord.Color.red())

    save_json(ECONOMY_FILE, economy)
    await interaction.response.send_message(embed=embed)

# ============================================
# COMANDO /ROB CON COOLDOWN
# ============================================

@app_commands.checks.cooldown(1, 600, key=lambda i: i.user.id) # 1 uso cada 600 segundos
@bot.tree.command(
    name="rob",
    description="Intenta robarle DomCoins a otro miembro del servidor",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(usuario="El usuario al que planeas robar")
async def rob(interaction: discord.Interaction, usuario: discord.Member):
    if usuario.id == interaction.user.id:
        return await interaction.response.send_message("❌ No puedes robarte a ti mismo.", ephemeral=True)
    if usuario.bot:
        return await interaction.response.send_message("❌ No puedes robarle a un bot.", ephemeral=True)

    economy = load_json(ECONOMY_FILE)
    inventory = load_json(INVENTORY_FILE)

    thief_id = str(interaction.user.id)
    victim_id = str(usuario.id)

    thief_balance = economy.get(thief_id, 5)
    victim_balance = economy.get(victim_id, 5)

    if victim_balance < 500:
        return await interaction.response.send_message("❌ La víctima debe tener al menos 500 DomCoins.", ephemeral=True)

    if thief_balance <= 5:
        return await interaction.response.send_message("⚠️ Estás en el saldo de reserva mínimo. No puedes cometer crímenes.", ephemeral=True)

    if victim_id in inventory and inventory[victim_id].get("espejo", 0) > 0:
        inventory[victim_id]["espejo"] -= 1
        save_json(INVENTORY_FILE, inventory) # <--- Guardamos el consumo del espejo
        
        multa = int(thief_balance * 0.15) if thief_balance > 1000 else 300
        economy[thief_id] = max(5, thief_balance - multa)
        economy[victim_id] = economy.get(victim_id, 5) + multa
        save_json(ECONOMY_FILE, economy)

        embed = discord.Embed(title="🔮 ¡ESPEJO INVERSOR ACTIVADO!", description=f"El ataque fue devuelto a {interaction.user.mention}.", color=discord.Color.purple())
        return await interaction.response.send_message(embed=embed)

    if random.random() < 0.35:  
        robbed_amount = random.randint(int(victim_balance * 0.10), int(victim_balance * 0.25))
        if (victim_balance - robbed_amount) < 5: robbed_amount = victim_balance - 5
        economy[thief_id] = economy.get(thief_id, 5) + robbed_amount
        economy[victim_id] -= robbed_amount
        embed = discord.Embed(title="🥷 ROBO EXITOSO", description=f"Le robaste **{robbed_amount:,} DomCoins** a {usuario.mention}.", color=discord.Color.green())
    else:
        multa = random.randint(200, 600)
        economy[thief_id] = max(5, thief_balance - multa)
        embed = discord.Embed(title="👮 ¡TE DETUVO LA POLICÍA!", description="El plan falló y fuiste multado.", color=discord.Color.red())

    save_json(ECONOMY_FILE, economy)
    await interaction.response.send_message(embed=embed)

@rob.error
async def rob_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(f"⏳ ¡Cuidado! Estás muy nervioso, espera **{int(error.retry_after)} segundos** para intentar otro robo.", ephemeral=True)


# =========================
# DATA DE PRODUCTOS DE LA TIENDA
# =========================
ITEMS_DATA = {
    "adicto": {"name": "[🎰] Adicto al Juego", "cost": 4000, "type": "role", "id": ROL_ADDICT_ID, "info": "Te otorga el Rol de Título permanente de [🎰] Adicto al Juego."},
    "magnate": {"name": "[💸] El Magnate", "cost": 10000, "type": "role", "id": ROL_MAGNATE_ID, "info": "Te otorga el Rol de Título permanente de [💸] El Magnate."},
    "viajero": {"name": "[🪐] Viajero Espacial", "cost": 6000, "type": "role", "id": ROL_VIAJERO_ID, "info": "Te otorga el Rol de Título permanente de [🪐] Viajero Espacial."},
    "humo": {"name": "💨 Bomba de Humo", "cost": 4000, "type": "consumable", "info": "Ítem de Troleo. Modifica el apodo de un usuario durante 2 horas en el servidor y le congela el canal de cambio de nombres."},
    "silencio": {"name": "🤫 Carta de Silencio", "cost": 3500, "type": "consumable", "info": "Ítem de Troleo. Silencia dinámicamente a un usuario en el chat por 1 minuto."},
    "virus": {"name": "☣️ Virus del Chat", "cost": 2500, "type": "consumable", "info": "Ítem de Troleo. Infecta los textos de un amigo durante 5 minutos."},
    "espejo": {"name": "🔮 Espejo Inversor", "cost": 5000, "type": "passive", "info": "Defensa Pasiva Automática. Te protege contra robos de `/rob`."}
}

# =========================
# TIENDA INTERACTIVA (/SHOP)
# =========================
@bot.tree.command(
    name="shop",
    description="Abrir la tienda interactiva del servidor",
    guild=discord.Object(id=GUILD_ID)
)
async def shop(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛒 TIENDA DEL SERVIDOR",
        description="Presiona el botón de abajo para desplegar el catálogo de productos interactivos.",
        color=discord.Color.gold()
    )
    await interaction.response.send_message(embed=embed, view=ShopView())

class ShopView(View):
    def __init__(self):
        super().__init__(timeout=180)

    @discord.ui.button(label="🛒 Ver Catálogo de Productos", style=discord.ButtonStyle.green)
    async def open_catalog(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="🛒 CATÁLOGO DE PRODUCTOS", description="Selecciona el producto que te interesa administrar:", color=discord.Color.gold())
        for k, v in ITEMS_DATA.items():
            embed.add_field(name=v["name"], value=f"Precio: `{v['cost']:,}` DomCoins", inline=False)
        await interaction.response.send_message(embed=embed, view=CatalogSelectionView(), ephemeral=True)

class CatalogSelectionView(View):
    def __init__(self):
        super().__init__(timeout=120)

    @discord.ui.button(label="🎰 Título: Adicto", style=discord.ButtonStyle.primary)
    async def buy_adicto(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(embed=self.get_embed("adicto"), view=ProductActionView("adicto"), ephemeral=True)

    @discord.ui.button(label="💸 Título: Magnate", style=discord.ButtonStyle.primary)
    async def buy_magnate(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(embed=self.get_embed("magnate"), view=ProductActionView("magnate"), ephemeral=True)

    @discord.ui.button(label="🪐 Título: Viajero", style=discord.ButtonStyle.primary)
    async def buy_viajero(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(embed=self.get_embed("viajero"), view=ProductActionView("viajero"), ephemeral=True)

    @discord.ui.button(label="💨 Bomba de Humo", style=discord.ButtonStyle.secondary)
    async def buy_humo(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(embed=self.get_embed("humo"), view=ProductActionView("humo"), ephemeral=True)

    @discord.ui.button(label="🤫 Carta Silencio", style=discord.ButtonStyle.secondary)
    async def buy_silencio(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(embed=self.get_embed("silencio"), view=ProductActionView("silencio"), ephemeral=True)

    @discord.ui.button(label="☣️ Virus Chat", style=discord.ButtonStyle.secondary)
    async def buy_virus(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(embed=self.get_embed("virus"), view=ProductActionView("virus"), ephemeral=True)

    @discord.ui.button(label="🔮 Espejo Inversor", style=discord.ButtonStyle.danger)
    async def buy_espejo(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(embed=self.get_embed("espejo"), view=ProductActionView("espejo"), ephemeral=True)

    def get_embed(self, key):
        item = ITEMS_DATA[key]
        return discord.Embed(title=f"📦 Producto Seleccionado: {item['name']}", description=f"Precio: **{item['cost']:,} DomCoins**\n¿Qué acción deseas tomar?", color=discord.Color.blue())

class ProductActionView(View):
    def __init__(self, item_key):
        super().__init__(timeout=60)
        self.item_key = item_key

    @discord.ui.button(label="ℹ️ Ver Información", style=discord.ButtonStyle.secondary)
    async def info_button(self, interaction: discord.Interaction, button: Button):
        item = ITEMS_DATA[self.item_key]
        embed = discord.Embed(title=f"ℹ️ Información de uso: {item['name']}", description=item["info"], color=discord.Color.orange())
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="🛒 Proceder a la Compra", style=discord.ButtonStyle.green)
    async def checkout_button(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="⚠️ VENTANA DE CONFIRMACIÓN", description=f"¿Estás seguro de comprar **{ITEMS_DATA[self.item_key]['name']}**?", color=discord.Color.red())
        await interaction.response.send_message(embed=embed, view=ConfirmPurchaseView(self.item_key), ephemeral=True)

class ConfirmPurchaseView(View):
    def __init__(self, item_key):
        super().__init__(timeout=60)
        self.item_key = item_key

    @discord.ui.button(label="✅ Sí, confirmar compra", style=discord.ButtonStyle.green)
    async def yes(self, interaction: discord.Interaction, button: Button):
        economy = load_json(ECONOMY_FILE)
        user_id = str(interaction.user.id)
        balance = economy.get(user_id, 5)
        item = ITEMS_DATA[self.item_key]

        if balance < item["cost"]:
            return await interaction.response.send_message(f"❌ No tienes DomCoins suficientes.", ephemeral=True)

        # REGLA ESTRATÉGICA: No permitir comprar si se queda con menos de 5 monedas base
        if (balance - item["cost"]) < 5:
            return await interaction.response.send_message("⚠️ Protección activada: Esta compra te dejaría por debajo de tu fondo mínimo seguro de 5 DomCoins. ¡Operación anulada!", ephemeral=True)

        economy[user_id] -= item["cost"]
        save_json(ECONOMY_FILE, economy)

        if item["type"] == "role":
            guild = interaction.guild
            role = guild.get_role(item["id"])
            if role:
                try:
                    await interaction.user.add_roles(role)
                except discord.Forbidden:
                    return await interaction.response.send_message("❌ Error de jerarquía: Sube el rol del bot en los ajustes del servidor.", ephemeral=True)

        elif item["type"] in ["consumable", "passive"]:
            inventory = load_json(INVENTORY_FILE)
            if user_id not in inventory:
                inventory[user_id] = {}
            inventory[user_id][self.item_key] = inventory[user_id].get(self.item_key, 0) + 1
            save_json(INVENTORY_FILE, inventory)

        embed = discord.Embed(title="✅ COMPRA REALIZADA", description=f"Adquiriste correctamente: **{item['name']}**.", color=discord.Color.green())
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="❌ No, cancelar todo", style=discord.ButtonStyle.danger)
    async def no(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message("❌ Compra anulada.", ephemeral=True)

# ============================================
# COMANDO /DONAR
# ============================================
@bot.tree.command(
    name="donar",
    description="Dona DomCoins a otro usuario de forma segura",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(usuario="El usuario que recibirá las monedas", cantidad="La cantidad de DomCoins a donar")
async def donar(interaction: discord.Interaction, usuario: discord.Member, cantidad: int):
    if cantidad <= 0:
        return await interaction.response.send_message("❌ La cantidad debe ser mayor a 0.", ephemeral=True)
    if usuario.id == interaction.user.id:
        return await interaction.response.send_message("❌ No puedes donarte a ti mismo.", ephemeral=True)

    economy = load_json(ECONOMY_FILE)
    donante_id = str(interaction.user.id)
    receptor_id = str(usuario.id)

    # Verificamos fondos del donante (minimo 5)
    if economy.get(donante_id, 5) < cantidad:
        return await interaction.response.send_message("❌ No tienes suficientes fondos para esta donación.", ephemeral=True)

    # Realizamos la transferencia
    economy[donante_id] -= cantidad
    economy[receptor_id] = economy.get(receptor_id, 5) + cantidad
    
    save_json(ECONOMY_FILE, economy)

    embed = discord.Embed(
        title="🎁 ¡DONACIÓN REALIZADA!",
        description=f"{interaction.user.mention} le ha donado **{cantidad:,} DomCoins** a {usuario.mention}.",
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed)

# ============================================
# COMANDOS ADMINISTRATIVOS: /ADDCOINS Y /REMOVECOINS
# ============================================
ID_ROL_STAFF_COINS = 1511067014347882526

@bot.tree.command(
    name="addcoins",
    description="Añade DomCoins a la cuenta de un usuario (Solo personal autorizado)",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(usuario="El usuario que recibirá las monedas", cantidad="La cantidad de DomCoins a añadir")
async def addcoins(interaction: discord.Interaction, usuario: discord.Member, cantidad: int):
    role_autorizado = interaction.guild.get_role(ID_ROL_STAFF_COINS)
    if role_autorizado not in interaction.user.roles:
        return await interaction.response.send_message("❌ Acceso denegado. No tienes el rol de Staff.", ephemeral=True)

    if cantidad <= 0:
        return await interaction.response.send_message("❌ La cantidad debe ser mayor a 0.", ephemeral=True)

    economy = load_json(ECONOMY_FILE)
    user_id = str(usuario.id)
    economy[user_id] = economy.get(user_id, 5) + cantidad
    save_json(ECONOMY_FILE, economy)

    await interaction.response.send_message(f"💸 Se añadieron **{cantidad:,} DomCoins** a {usuario.mention}.")

@bot.tree.command(
    name="removecoins",
    description="Remueve DomCoins de la cuenta de un usuario (Solo personal autorizado)",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(usuario="El usuario al que se le removerán las monedas", cantidad="La cantidad de DomCoins a remover")
async def removecoins(interaction: discord.Interaction, usuario: discord.Member, cantidad: int):
    role_autorizado = interaction.guild.get_role(ID_ROL_STAFF_COINS)
    if role_autorizado not in interaction.user.roles:
        return await interaction.response.send_message("❌ Acceso denegado. No tienes el rol de Staff.", ephemeral=True)

    if cantidad <= 0:
        return await interaction.response.send_message("❌ La cantidad debe ser mayor a 0.", ephemeral=True)

    economy = load_json(ECONOMY_FILE)
    user_id = str(usuario.id)
    balance = economy.get(user_id, 5)
    
    economy[user_id] = max(5, balance - cantidad)
    save_json(ECONOMY_FILE, economy)

    await interaction.response.send_message(f"📉 Se removieron **{cantidad:,} DomCoins** de {usuario.mention}.")

# =========================
# COMANDOS DE USO DE ITEMS
# =========================
@bot.tree.command(name="usar_bomba_humo", description="Usa una Bomba de Humo para forzar un apodo ridículo a alguien durante 2 hours", guild=discord.Object(id=GUILD_ID))
async def usar_humo(interaction: discord.Interaction, usuario: discord.Member, nuevo_apodo: str):
    inventory = load_json(INVENTORY_FILE)
    user_id = str(interaction.user.id)

    if inventory.get(user_id, {}).get("humo", 0) <= 0:
        return await interaction.response.send_message("❌ No tienes Bombas de Humo en tu mochila.", ephemeral=True)

    if usuario.id == interaction.guild.owner_id:
        return await interaction.response.send_message("❌ No puedes cambiarle apodos al dueño.", ephemeral=True)

    try:
        old_display_name = usuario.display_name
        await usuario.edit(nick=nuevo_apodo)
        
        inventory[user_id]["humo"] -= 1
        save_json(INVENTORY_FILE, inventory)

        smoke_users = load_json(SMOKE_USERS_FILE)
        expire = (datetime.utcnow() + timedelta(hours=2)).isoformat()
        smoke_users[str(usuario.id)] = {"old_nick": old_display_name, "expire": expire}
        save_json(SMOKE_USERS_FILE, smoke_users)

        await interaction.response.send_message(f"💨 ¡BOMBA DE HUMO LANZADA! El apodo de {usuario.mention} ha sido transformado en **{nuevo_apodo}** durante 2 horas. El canal de nombres quedó bloqueado para él.")
    except discord.Forbidden:
        await interaction.response.send_message("❌ Error de permisos jerárquicos: El bot no puede alterar el nick de este usuario.", ephemeral=True)

@bot.tree.command(name="usar_silencio", description="Usa la Carta de Silencio para desintegrar textos de alguien por 1 minuto", guild=discord.Object(id=GUILD_ID))
async def usar_silencio(interaction: discord.Interaction, usuario: discord.Member):
    inventory = load_json(INVENTORY_FILE)
    user_id = str(interaction.user.id)

    if inventory.get(user_id, {}).get("silencio", 0) <= 0:
        return await interaction.response.send_message("❌ No tienes Cartas de Silencio.", ephemeral=True)

    inventory[user_id]["silencio"] -= 1
    save_json(INVENTORY_FILE, inventory)

    muted = load_json(MUTED_USERS_FILE)
    expire = (datetime.utcnow() + timedelta(minutes=1)).isoformat()
    muted[str(usuario.id)] = expire
    save_json(MUTED_USERS_FILE, muted)

    await interaction.response.send_message(f"🤫 **¡SHHH!** Se aplicó una Carta de Silencio sobre {usuario.mention}. Sus textos serán borrados dinámicamente por 1 minuto.")

@bot.tree.command(name="usar_virus", description="Infecta el chat de un usuario rompiendo sus mensajes por 5 minutos", guild=discord.Object(id=GUILD_ID))
async def usar_virus(interaction: discord.Interaction, usuario: discord.Member):
    inventory = load_json(INVENTORY_FILE)
    user_id = str(interaction.user.id)

    if inventory.get(user_id, {}).get("virus", 0) <= 0:
        return await interaction.response.send_message("❌ No posees el Virus del Chat.", ephemeral=True)

    inventory[user_id]["virus"] -= 1
    save_json(INVENTORY_FILE, inventory)

    virus = load_json(VIRUS_USERS_FILE)
    expire = (datetime.utcnow() + timedelta(minutes=5)).isoformat()
    virus[str(usuario.id)] = expire
    save_json(VIRUS_USERS_FILE, virus)

    await interaction.response.send_message(f"☣️ **¡INFECTADO!** {usuario.mention} ha contraído el Virus del Chat. Sus mensajes saldrán desfigurados por 5 minutos.")

# =========================
# EVENTOS: ON_MESSAGE 
# =========================
def distorsionar_texto(texto):
    raros = ["☣️", "🥴", "🤖", "🔥", "❌", "💬", "👾"]
    return "".join(c + random.choice(["", "̶", "̳", "̸"]) for c in texto) + f" {random.choice(raros)}"

@bot.event
async def on_message(message):
    if message.author.bot or not message.guild:
        return

    user_id = str(message.author.id)
    now = datetime.utcnow()

    # 1. CONTROL DE CARTA DE SILENCIO
    muted = load_json(MUTED_USERS_FILE)
    if user_id in muted:
        if now < datetime.fromisoformat(muted[user_id]):
            try:
                await message.delete()
                return
            except:
                pass
        else:
            del muted[user_id]
            save_json(MUTED_USERS_FILE, muted)

    # 2. CONTROL DE VIRUS DEL CHAT
    virus = load_json(VIRUS_USERS_FILE)
    if user_id in virus:
        if now < datetime.fromisoformat(virus[user_id]):
            texto_bugeado = distorsionar_texto(message.content)
            try:
                await message.delete()
                webhook = await message.channel.create_webhook(name=message.author.display_name)
                await webhook.send(content=texto_bugeado, avatar_url=message.author.display_avatar.url)
                await webhook.delete()
                return
            except:
                pass
        else:
            del virus[user_id]
            save_json(VIRUS_USERS_FILE, virus)

    # 3. CONTROL DEL CANAL EXCLUSIVO PARA CAMBIAR NOMBRES + BLOQUEO POR BOMBA DE HUMO
    if message.channel.id == ID_CANAL_NOMBRES:
        smoke_users = load_json(SMOKE_USERS_FILE)
        
        if user_id in smoke_users:
            if now < datetime.fromisoformat(smoke_users[user_id]["expire"]):
                try:
                    await message.delete()
                except:
                    pass
                msg = await message.channel.send(f"❌ {message.author.mention}, ¡no puedes cambiarte el nombre! Estás bajo los efectos de una **Bomba de Humo** por 2 horas.")
                await asyncio.sleep(5)
                try:
                    await msg.delete()
                except:
                    pass
                return
            else:
                del smoke_users[user_id]
                save_json(SMOKE_USERS_FILE, smoke_users)

        nuevo_nombre = message.content.strip()
        if len(nuevo_nombre) > 32:
            await message.channel.send(f"❌ {message.author.mention}, el nombre es muy largo.")
            return
        try:
            old = message.author.display_name
            await message.author.edit(nick=nuevo_nombre)
            await message.channel.send(f"✅ ¡Apodo cambiado! **{old}** ➡️ **{nuevo_nombre}**.")
        except discord.Forbidden:
            await message.channel.send("❌ Error: No puedo cambiarle el nombre a jerarquías altas o dueños.")
        return

    # 4. GANANCIA PASIVA POR MENSAJE (1-5 DomCoins)
    economy = load_json(ECONOMY_FILE)
    economy[user_id] = economy.get(user_id, 5) + random.randint(1, 5)
    save_json(ECONOMY_FILE, economy)

    # 5. INTEGRACIÓN DEL AURA DEL MAX BOOSTER ORIGINAL
    role = message.guild.get_role(MAX_BOOSTER_ROLE_ID)
    if role and role in message.author.roles:
        xp_data = load_json(XP_FILE)
        xp_data[user_id] = xp_data.get(user_id, 0) + 5
        save_json(XP_FILE, xp_data)

        aura_data = load_json(AURA_FILE)
        mostrar_aura = False

        if user_id not in aura_data:
            mostrar_aura = True
        else:
            ultima_vez = datetime.fromisoformat(aura_data[user_id])
            if now - ultima_vez >= timedelta(hours=9):
                mostrar_aura = True

        if mostrar_aura:
            titles = load_json(TITLES_FILE)
            titulo = titles.get(user_id, "Max Booster")
            embed = discord.Embed(title=f"👑 {titulo}", description=f"**{message.author.display_name}** ha hecho su entrada con poder.", color=discord.Color.gold())
            embed.set_thumbnail(url=message.author.display_avatar.url)
            await message.channel.send(embed=embed)

            economy[user_id] = economy.get(user_id, 5) + 50
            save_json(ECONOMY_FILE, economy)

            aura_data[user_id] = now.isoformat()
            save_json(AURA_FILE, aura_data)

    await bot.process_commands(message)

# =========================
# LOOPS DE EXPIRACIÓN Y PANELS
# =========================
@tasks.loop(minutes=1)
async def check_item_expirations():
    guild = bot.get_guild(GUILD_ID)
    if not guild:
        return

    now = datetime.utcnow()
    smoke_users = load_json(SMOKE_USERS_FILE)
    to_remove = []

    for user_id, data in smoke_users.items():
        if now >= datetime.fromisoformat(data["expire"]):
            member = guild.get_member(int(user_id))
            if member:
                try:
                    await member.edit(nick=data["old_nick"])
                except:
                    pass
            to_remove.append(user_id)

    for u in to_remove:
        del smoke_users[u]
    save_json(SMOKE_USERS_FILE, smoke_users)

@tasks.loop(minutes=9999999999)
async def update_panel():
    channel = bot.get_channel(RANK_CHANNEL_ID)
    if not channel:
        return

    economy = load_json(ECONOMY_FILE)
    top = sorted(economy.items(), key=lambda x: x[1], reverse=True)[:5]

    desc = ""
    for i, (user_id, coins) in enumerate(top, start=1):
        try:
            user = await bot.fetch_user(int(user_id))
            desc += f"**{i}. {user.name}** — {coins:,} 💰\n"
        except:
            desc += f"**{i}. Usuario Desconocido** — {coins:,} 💰\n"

    embed = discord.Embed(title="📊 TOP 5 DEL SERVIDOR", description=desc if desc else "Sin transacciones registradas.", color=discord.Color.blue())
    await channel.send(embed=embed)

# =========================
# EJECUCIÓN
# =========================
if TOKEN:
    keep_alive()

    bot.run(TOKEN)
else:
    print("❌ ERROR: No se encontró la variable 'DISCORD_TOKEN' en el archivo .env")