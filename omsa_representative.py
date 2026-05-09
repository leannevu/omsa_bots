import discord
from discord.ext import commands
import csv
from datetime import datetime
import os
from dotenv import load_dotenv

TOKEN = os.getenv("representative_token")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.reactions = True

bot = commands.Bot(command_prefix="!", intents=intents)

reaction_role_message_id = None

REACTION_ROLE_MAP = {
    "1️⃣": "6200 student",
    "2️⃣": "7641 student",
    "3️⃣": "7646 student",
    "4️⃣": "6040 student",
    "5️⃣": "6242 student",
    "6️⃣": "6501 student",
    "7️⃣": "7406 student",
    "8️⃣": "6201 student",
    "9️⃣" : "6203 student"
}

program_REACTION_ROLE_MAP = {
    "🐝": "OMSA",
    "💻": "OMSCS"
}

COURSE_CHANNEL_ROLE_MAP = { 
    "cs6200": "6200 student",
    "cs7641": "7641 student",
    "cs7646": "7646 student",
    "cse6040": "6040 student",
    "cse6242": "6242 student",
    "isye6501": "6501 student",
    "isye7406": "7406 student",
    "mgt6201": "6201 student",
    "mgt6203" : "6203 student"
}

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

def log_role_update(member, role_name, added=True, role_type="course"):

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    action = "Added" if added else "Removed"

    update = f"{action} {role_type} role {role_name} for {member.display_name}"

    with open("role_update_log.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([timestamp, update])

@bot.event
async def on_member_join(member):
    try:
        await member.send(
              f"Welcome to the server, {member.mention}!\n"
            "Please read the rules and react in #rules to gain access to course channels.\n\n"
            "*This is an automated message from the GT OMSA Discord server.*"
        )
        print(f"Sent welcome DM to {member.display_name}")

    except Exception as e:
        print(f"Could not DM {member.display_name}: {e}")

def get_reaction_message_id():

    try:
        with open("reaction_message_id.txt", "r") as file:
            return int(file.read().strip())

    except:
        return None

def get_program_reaction_message_id():
    try:
        with open("program_reaction_message_id.txt", "r") as file:
            return int(file.read().strip())
    except:
        return None
    

def get_channel_name_from_role(role_name):

    for channel_name, mapped_role_name in COURSE_CHANNEL_ROLE_MAP.items():

        if mapped_role_name == role_name:
            return channel_name

    return None

## -- SEND AND CREATE MESSAGE ID FOR REACTIONS -- 
@bot.command()
@commands.has_permissions(administrator=True)
async def setup_reaction_roles(ctx):

    message = await ctx.send(
        "React below to gain access to course channels:\n\n"
        "1️⃣ = CS6200\n"
        "2️⃣ = CS7641\n"
        "3️⃣ = CS7646\n"
        "4️⃣ = CSE6040\n"
        "5️⃣ = CSE6242\n"
        "6️⃣ = ISYE6501\n"
        "7️⃣ = ISYE7406\n"
        "8️⃣ = MGT6201\n"
        "9️⃣ = MGT6203"
    )

    for emoji in REACTION_ROLE_MAP.keys():
        await message.add_reaction(emoji)

    with open("reaction_message_id.txt", "w") as file:
        file.write(str(message.id))

    print(f"Saved reaction role message ID: {message.id}")

@bot.command()
@commands.has_permissions(administrator=True)
async def setup_program_roles(ctx):

    message = await ctx.send(
        "React below to gain access to program roles:\n\n"
        "🐝 = OMSA\n"
        "💻 = OMSCS"
    )

    for emoji in program_REACTION_ROLE_MAP.keys():
        await message.add_reaction(emoji)

    with open("program_reaction_message_id.txt", "w") as file:
        file.write(str(message.id))

## -- REACTION ADD / REMOVE FOR ABOVE MESSAGE ID -- ##
## helper function for send_role_update_message
def get_channel_name_from_role(role_name):

    for channel_name, mapped_role_name in COURSE_CHANNEL_ROLE_MAP.items():

        if mapped_role_name == role_name:
            return channel_name

    return None

## helper function for on_raw_reaction_add and on_raw_reaction_remove
async def send_role_update_message(member, role_name, added=True, role_type="course"):

    try:
        if role_type == "course":

            channel_name = get_channel_name_from_role(role_name)

            if channel_name is None:
                channel_text = "the course channel"
            else:
                channel_text = f"#{channel_name}"

            if added:
                message = f"You now have access to {channel_text} as a {role_name}."
            else:
                message = f"Your access to {channel_text} as a {role_name} has been removed."

        elif role_type == "program":

            if added:
                message = f"You now have the {role_name} role."
            else:
                message = f"Your {role_name} role has been removed."

        else:
            message = f"Your {role_name} role was updated."
        
        await member.send(message)

    except Exception as e:
        print(f"Could not DM {member.display_name}: {e}")

@bot.event
async def on_raw_reaction_add(payload):

    if payload.member is None or payload.member.bot:
        return

    guild = bot.get_guild(payload.guild_id)

    # program ROLES: OMSA / OMSCS
    program_reaction_message_id = get_program_reaction_message_id()

    if payload.message_id == program_reaction_message_id:

        role_name = program_REACTION_ROLE_MAP.get(str(payload.emoji))

        if role_name is None:
            return

        role = discord.utils.get(guild.roles, name=role_name)

        if role is None:
            return

        await payload.member.add_roles(role)
        await send_role_update_message(
            payload.member,
            role_name,
            added=True,
            role_type='program'
        )
        log_role_update(payload.member, role_name, added=True, role_type='program')

        return

    # COURSE ROLES
    reaction_message_id = get_reaction_message_id()

    if payload.message_id != reaction_message_id:
        return

    role_name = REACTION_ROLE_MAP.get(str(payload.emoji))

    if role_name is None:
        return

    role = discord.utils.get(guild.roles, name=role_name)

    if role is None:
        return

    await payload.member.add_roles(role)

    await send_role_update_message(
        payload.member,
        role_name,
        added=True,
        role_type='course'
    )

    log_role_update(payload.member, role_name, added=True, role_type='course')


@bot.event
async def on_raw_reaction_remove(payload):

    guild = bot.get_guild(payload.guild_id)

    if guild is None:
        return

    member = guild.get_member(payload.user_id)

    if member is None or member.bot:
        return

    # program ROLES: OMSA / OMSCS
    program_reaction_message_id = get_program_reaction_message_id()

    if payload.message_id == program_reaction_message_id:

        role_name = program_REACTION_ROLE_MAP.get(str(payload.emoji))

        if role_name is None:
            return

        role = discord.utils.get(guild.roles, name=role_name)

        if role is None:
            return

        await member.remove_roles(role)
        await send_role_update_message(
            member,
            role_name,
            added=False,
            role_type='program'
        )
        log_role_update(member, role_name, added='False', role_type='program')

        return

    # COURSE ROLES
    reaction_message_id = get_reaction_message_id()

    if payload.message_id != reaction_message_id:
        return

    role_name = REACTION_ROLE_MAP.get(str(payload.emoji))

    if role_name is None:
        return

    role = discord.utils.get(guild.roles, name=role_name)

    if role is None:
        return

    await member.remove_roles(role)

    await send_role_update_message(
        member,
        role_name,
        added=False,
        role_type='course'
    )

    log_role_update(member, role_name, added=False, role_type='course')


bot.run(TOKEN)