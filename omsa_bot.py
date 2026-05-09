import discord
from discord.ext import commands
from dotenv import load_dotenv
import os

TOKEN = os.getenv("bot_token")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True



bot = commands.Bot(command_prefix="!", intents=intents)
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

COURSES_TO_REMOVE = {
    "6200 student",
    "7641 student",
    "7646 student",
    "6040 student",
    "6242 student",
    "6501 student",
    "7406 student",
    "6201 student",
    "6203 student"
    }


@bot.command()
@commands.has_permissions(manage_roles=True)
async def reset_roles(ctx, *roles: discord.Role):

    if not roles:
        await ctx.send("No roles were provided.")
        return

    results = []

    for role in roles:
        print('Removing {role}...')

        removed_count = 0

        members_with_role = list(role.members)

        for member in members_with_role:

            try:
                await member.remove_roles(role)
                removed_count += 1

            except Exception as e:
                print(f"Failed removing {role.name} from {member.display_name}: {e}")

        results.append(f"{role.name}: {removed_count} removed")

    final_message = "\n".join(results)

    await ctx.send(
        f"Finished resetting selected roles:\n\n{final_message}"
    )



@bot.command()
@commands.has_permissions(manage_roles=True)
async def reset_all_course_roles(ctx):

    results = []

    for role in ctx.guild.roles:
        print('Remmoving {role}...')

        if role.name not in COURSES_TO_REMOVE:
            continue

        removed_count = 0

        members_with_role = list(role.members)

        for member in members_with_role:

            try:
                await member.remove_roles(role)
                removed_count += 1

            except Exception as e:
                print(f"Failed removing {role.name} from {member.display_name}: {e}")

        results.append(f"{role.name}: {removed_count} removed")

    final_message = "\n".join(results)

    await ctx.send(
        f"Finished resetting all course roles:\n\n{final_message}"
    )

@bot.command()
@commands.has_permissions(administrator=True)
async def sync_course_role_permissions(ctx):

    permissions = discord.Permissions(
        view_channel=True,
        manage_channels=False,
        manage_roles=False,
        create_expressions=True,
        manage_expressions=False,
        view_audit_log=False,
        manage_webhooks=False,
        manage_guild=False,

        create_instant_invite=False,
        change_nickname=True,
        manage_nicknames=False,
        kick_members=False,
        ban_members=False,
        moderate_members=False,

        send_messages=True,
        send_messages_in_threads=True,
        create_public_threads=True,
        create_private_threads=True,
        embed_links=True,
        attach_files=True,
        add_reactions=True,
        use_external_emojis=True,
        use_external_stickers=True,
        mention_everyone=True,
        manage_messages=False,
        manage_threads=False,
        read_message_history=True,
        send_tts_messages=True,
        send_voice_messages=True,
        create_polls=True,

        connect=True,
        speak=True,
        stream=True,
        use_soundboard=True,
        use_external_sounds=True,
        use_voice_activation=True,
        priority_speaker=True,
        mute_members=False,
        deafen_members=False,
        move_members=False,
        set_voice_channel_status=True,

        use_application_commands=True,
        use_embedded_activities=True,
        use_external_apps=False,

        create_events=True,
        manage_events=False,

        administrator=False
    )

    results = []

    for role_name in COURSES_TO_REMOVE:
        role = discord.utils.get(ctx.guild.roles, name=role_name)

        if role is None:
            results.append(f"{role_name}: role not found")
            continue

        try:
            await role.edit(
                permissions=permissions,
                reason="Syncing course role permissions"
            )
            results.append(f"{role.name}: permissions updated")

        except Exception as e:
            results.append(f"{role_name}: failed — {e}")

    await ctx.send(
        "Finished syncing course role permissions:\n\n" + "\n".join(results)
    )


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


@bot.command()
@commands.has_permissions(administrator=True)
async def sync_course_channels(ctx):

    guild = ctx.guild

    monitor_role = discord.utils.get(guild.roles, name="monitor")
    bot_role = discord.utils.get(guild.roles, name="OMSA_bot")

    results = []

    for channel_name, role_name in COURSE_CHANNEL_ROLE_MAP.items():

        channel = discord.utils.get(guild.text_channels, name=channel_name)
        course_role = discord.utils.get(guild.roles, name=role_name)

        if channel is None:
            results.append(f"{channel_name}: channel not found")
            continue

        if course_role is None:
            results.append(f"{role_name}: role not found")
            continue

        try:
            # Clear existing overwrites first
            for target in list(channel.overwrites.keys()):
                await channel.set_permissions(target, overwrite=None)

            # Make private by denying @everyone
            await channel.set_permissions(
                guild.default_role,
                view_channel=False
            )

            # Allow matching course role
            await channel.set_permissions(
                course_role,
                view_channel=True
            )

            # Allow monitor
            if monitor_role:
                await channel.set_permissions(
                    monitor_role,
                    view_channel=True
                )

            # Allow bot
            if bot_role:
                await channel.set_permissions(
                    bot_role,
                    view_channel=True
                )

            results.append(f"{channel_name}: synced with {role_name}")

        except Exception as e:
            results.append(f"{channel_name}: failed — {e}")

    await ctx.send(
        "Finished syncing course channel permissions:\n\n" + "\n".join(results)
    )

bot.run(TOKEN)

