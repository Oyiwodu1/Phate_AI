import flet as ft

from services.assistant import get_response
from services.storage import (
    create_conversation,
    delete_conversation,
    get_conversations,
    get_messages,
    save_messages,
)


def display_message(message, role, messages_column):
    is_user = role == "user"
    messages_column.controls.append(
        ft.Row(
            controls=[
                ft.Container(
                    content=ft.Text(
                        message,
                        color="#FFFFFF",
                        size=16,
                        selectable=True,
                    ),
                    bgcolor="#51403A" if is_user else "#6B352A",
                    padding=15,
                    border_radius=12,
                    width=560,
                )
            ],
            alignment=ft.MainAxisAlignment.END if is_user else ft.MainAxisAlignment.START,
            expand=True,
        )
    )


def render_messages(messages, messages_column):
    messages_column.controls.clear()
    for item in messages:
        display_message(item["content"], item["role"], messages_column)
    messages_column.update()


def refresh_history(history_column, messages, messages_column, active_chat_id, page):
    history_column.controls.clear()
    for conversation in get_conversations():
        history_column.controls.append(
            ft.Row(
                controls=[
                    ft.TextButton(
                        text=conversation["title"][:24],
                        expand=True,
                        on_click=lambda e, cid=conversation["id"]: load_chat(
                            cid, messages, messages_column, active_chat_id, history_column, page
                        ),
                    ),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_color="#D9C6B5",
                        tooltip="Delete conversation",
                        on_click=lambda e, cid=conversation["id"]: remove_chat(
                            cid, messages, messages_column, active_chat_id, history_column, page
                        ),
                    ),
                ],
                spacing=2,
            )
        )
    history_column.update()


def persist_active(messages, active_chat_id):
    if messages:
        title = next(
            (item["content"].strip().replace("\n", " ")[:48] for item in messages if item["role"] == "user"),
            "New conversation",
        )
        active_chat_id[0] = save_messages(active_chat_id[0], title, messages)


def load_chat(conversation_id, messages, messages_column, active_chat_id, history_column, page):
    if active_chat_id[0] != conversation_id:
        persist_active(messages, active_chat_id)
    messages.clear()
    messages.extend(get_messages(conversation_id))
    active_chat_id[0] = conversation_id
    render_messages(messages, messages_column)
    refresh_history(history_column, messages, messages_column, active_chat_id, page)


def remove_chat(conversation_id, messages, messages_column, active_chat_id, history_column, page):
    delete_conversation(conversation_id)
    if active_chat_id[0] == conversation_id:
        messages.clear()
        active_chat_id[0] = None
        render_messages(
            [{"role": "assistant", "content": "Hello! I'm Echo. How can I help you?"}],
            messages_column,
        )
    refresh_history(history_column, messages, messages_column, active_chat_id, page)
    page.update()


async def send_message(
    e, message_input, send_button, messages, messages_column,
    active_chat_id, history_column, page
):
    prompt = (message_input.value or "").strip()
    if not prompt:
        return

    messages.append({"role": "user", "content": prompt})
    display_message(prompt, "user", messages_column)
    message_input.value = ""
    send_button.disabled = True
    page.update()

    try:
        answer = await get_response(messages)
    except Exception as exc:
        answer = f"I couldn't complete that request. {exc}"

    messages.append({"role": "assistant", "content": answer})
    display_message(answer, "assistant", messages_column)
    persist_active(messages, active_chat_id)
    refresh_history(history_column, messages, messages_column, active_chat_id, page)
    send_button.disabled = False
    message_input.focus()
    page.update()


def start_new_chat(messages, messages_column, active_chat_id, history_column, page):
    persist_active(messages, active_chat_id)
    messages.clear()
    active_chat_id[0] = None
    render_messages(
        [{"role": "assistant", "content": "Hello! I'm Echo. How can I help you?"}],
        messages_column,
    )
    refresh_history(history_column, messages, messages_column, active_chat_id, page)


def main(page: ft.Page):
    page.title = "Echo — Listen. Think. Assist."
    page.window.width = 1100
    page.window.height = 750
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#242323"
    page.padding = 18

    messages = []
    active_chat_id = [None]

    history_column = ft.Column(controls=[], spacing=5, scroll=ft.ScrollMode.AUTO)
    messages_column = ft.Column(
        controls=[],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        auto_scroll=True,
    )

    message_input = ft.TextField(
        hint_text="Message Echo...",
        expand=True,
        border_radius=15,
        bgcolor="#393432",
        hint_style=ft.TextStyle(color="#D9C6B5"),
        text_style=ft.TextStyle(color="#F5EEE5"),
        multiline=True,
        min_lines=1,
        max_lines=4,
        on_submit=lambda e: send_message(
            e, message_input, send_button, messages, messages_column,
            active_chat_id, history_column, page
        ),
    )
    send_button = ft.Button(
        content="Send",
        bgcolor="#FFF1A6",
        color="#6B352A",
        on_click=lambda e: send_message(
            e, message_input, send_button, messages, messages_column,
            active_chat_id, history_column, page
        ),
    )

    sidebar = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Echo", size=28, weight=ft.FontWeight.BOLD, color="#FFF1A6"),
                ft.Button(
                    content="+ New Chat",
                    bgcolor="#6B352A",
                    color="#FFF1A6",
                    on_click=lambda e: start_new_chat(
                        messages, messages_column, active_chat_id,
                        history_column, page
                    ),
                ),
                ft.Text("WORKSPACE", color="#D9C6B5", size=12),
                ft.Text("Chat History", color="#F5EEE5", weight=ft.FontWeight.BOLD),
                history_column,
                ft.Divider(color="#51403A"),
                ft.Text("Projects", color="#D9C6B5"),
                ft.Text("Tasks", color="#D9C6B5"),
                ft.Text("Settings", color="#D9C6B5"),
                ft.Container(expand=True),
                ft.Text("Your conversations stay on this device.", size=11, color="#D9C6B5"),
            ],
            expand=True,
            spacing=12,
        ),
        width=235,
        bgcolor="#302723",
        padding=18,
        border_radius=15,
    )

    chat_area = ft.Container(
        content=messages_column,
        expand=True,
        bgcolor="#393432",
        padding=18,
        border_radius=20,
    )

    chat_interface = ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Icon(ft.Icons.GRAPHIC_EQ, color="#FFF1A6", size=34),
                    ft.Text("Hello, I'm Echo.", size=34, weight=ft.FontWeight.BOLD, color="#F5EEE5"),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            ft.Text("Listen. Think. Assist.", size=20, color="#FFF1A6"),
            ft.Text(
                "Your intelligent companion, ready to help you think, create and get things done.",
                size=14,
                italic=True,
                color="#D9C6B5",
            ),
            chat_area,
            ft.Row(controls=[message_input, send_button], alignment=ft.MainAxisAlignment.CENTER),
        ],
        spacing=15,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        expand=True,
    )

    page.add(
        ft.Row(
            controls=[sidebar, chat_interface],
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )

    # Restore saved conversations in the sidebar when Echo starts.
    refresh_history(history_column, messages, messages_column, active_chat_id, page)
    render_messages(
        [{"role": "assistant", "content": "Hello! I'm Echo. How can I help you?"}],
        messages_column,
    )
