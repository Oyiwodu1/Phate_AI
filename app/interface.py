import logging

import flet as ft

from services.assistant import get_response
from services.auth import log_in, sign_up
from services.storage import (
    delete_conversation,
    get_conversations,
    get_messages,
    save_messages,
)

logger = logging.getLogger(__name__)


def main(page: ft.Page):
    page.title = "Echo — Listen. Think. Assist."
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#242323"
    page.padding = 12

    def show_auth():
        page.controls.clear()
        email_input = ft.TextField(
            label="Email address",
            hint_text="you@example.com",
            keyboard_type=ft.KeyboardType.EMAIL,
            border_color="#6B352A",
            focused_border_color="#FFF1A6",
        )
        password_input = ft.TextField(
            label="Password",
            password=True,
            can_reveal_password=True,
            border_color="#6B352A",
            focused_border_color="#FFF1A6",
        )
        message = ft.Text("", color="#D9C6B5", size=13)
        heading = ft.Text("Welcome back", size=28, weight=ft.FontWeight.BOLD, color="#F5EEE5")
        subtitle = ft.Text("Sign in to continue your conversations.", color="#D9C6B5")
        submit_button = ft.Button(content="Log in", bgcolor="#6B352A", color="#FFF1A6")
        switch_button = ft.TextButton(content="Create an account", style=ft.ButtonStyle(color="#FFF1A6"))
        signup_mode = [False]

        def switch_mode(e):
            signup_mode[0] = not signup_mode[0]
            heading.value = "Create your Echo account" if signup_mode[0] else "Welcome back"
            subtitle.value = (
                "Your conversations will be saved to your private account."
                if signup_mode[0]
                else "Sign in to continue your conversations."
            )
            submit_button.content = "Create account" if signup_mode[0] else "Log in"
            switch_button.content = "Already have an account? Log in" if signup_mode[0] else "Create an account"
            message.value = ""
            page.update()

        def submit_auth(e):
            try:
                if signup_mode[0]:
                    user = sign_up(email_input.value, password_input.value)
                else:
                    user = log_in(email_input.value, password_input.value)
                page.session.set("echo_user_id", user["id"])
                page.session.set("echo_user_email", user["email"])
                show_app(user)
            except ValueError as exc:
                message.value = str(exc)
                message.color = "#FFF1A6"
                page.update()
            except Exception:
                logger.exception("Echo account authentication failed")
                message.value = "We couldn't complete that request. Please try again."
                page.update()

        submit_button.on_click = submit_auth
        switch_button.on_click = switch_mode
        password_input.on_submit = submit_auth

        auth_card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(ft.Icons.GRAPHIC_EQ, size=42, color="#FFF1A6"),
                    ft.Text("Echo", size=34, weight=ft.FontWeight.BOLD, color="#FFF1A6"),
                    ft.Text("Listen. Think. Assist.", color="#D9C6B5"),
                    ft.Container(height=12),
                    heading,
                    subtitle,
                    email_input,
                    password_input,
                    message,
                    ft.Container(content=submit_button, width=220),
                    switch_button,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=14,
                tight=True,
            ),
            width=420,
            padding=28,
            bgcolor="#302723",
            border_radius=20,
        )
        page.add(
            ft.Container(
                content=auth_card,
                expand=True,
                alignment=ft.Alignment.CENTER,
            )
        )
        page.update()

    def show_app(user):
        user_id = user["id"]
        user_email = user["email"]
        messages = []
        active_chat_id = [None]
        sidebar_open = [(page.width or 900) >= 760]
        active_view = ["chat"]
        is_mobile = [False]

        history_column = ft.Column(controls=[], spacing=4, scroll=ft.ScrollMode.AUTO, expand=True)
        messages_column = ft.Column(
            controls=[], spacing=12, scroll=ft.ScrollMode.AUTO, auto_scroll=True, expand=True
        )

        def display_message(message, role):
            is_user = role == "user"
            available_width = page.width or 900
            bubble_width = min(650, max(220, available_width * (0.78 if available_width < 760 else 0.62)))
            messages_column.controls.append(
                ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Text(message, color="#FFFFFF", size=16, selectable=True),
                            bgcolor="#51403A" if is_user else "#6B352A",
                            padding=15,
                            border_radius=14,
                            width=bubble_width,
                        )
                    ],
                    alignment=ft.MainAxisAlignment.END if is_user else ft.MainAxisAlignment.START,
                    expand=True,
                )
            )

        def render_messages():
            messages_column.controls.clear()
            for item in messages:
                display_message(item["content"], item["role"])
            messages_column.update()

        def persist_active():
            if messages:
                title = next(
                    (item["content"].strip().replace("\\n", " ")[:48]
                     for item in messages if item["role"] == "user"),
                    "New conversation",
                )
                active_chat_id[0] = save_messages(user_id, active_chat_id[0], title, messages)

        def refresh_history():
            history_column.controls.clear()
            conversations = get_conversations(user_id)
            if not conversations:
                history_column.controls.append(
                    ft.Text("Your conversations will appear here.", size=12, color="#D9C6B5")
                )
            for conversation in conversations:
                history_column.controls.append(
                    ft.Row(
                        controls=[
                            ft.TextButton(
                                content=conversation["title"][:28],
                                expand=True,
                                style=ft.ButtonStyle(color="#F5EEE5"),
                                on_click=lambda e, cid=conversation["id"]: load_chat(cid),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                icon_color="#D9C6B5",
                                tooltip="Delete conversation",
                                on_click=lambda e, cid=conversation["id"]: remove_chat(cid),
                            ),
                        ],
                        spacing=2,
                    )
                )
            history_column.update()

        def load_chat(conversation_id):
            if active_chat_id[0] != conversation_id:
                persist_active()
            messages.clear()
            messages.extend(get_messages(conversation_id, user_id))
            active_chat_id[0] = conversation_id
            active_view[0] = "chat"
            render_messages()
            refresh_history()
            render_layout()

        def remove_chat(conversation_id):
            delete_conversation(conversation_id, user_id)
            if active_chat_id[0] == conversation_id:
                messages.clear()
                active_chat_id[0] = None
                messages.append({"role": "assistant", "content": "Hello! I'm Echo. How can I help you?"})
                render_messages()
            refresh_history()
            page.update()

        def start_new_chat(e=None):
            persist_active()
            messages.clear()
            active_chat_id[0] = None
            active_view[0] = "chat"
            messages.append({"role": "assistant", "content": "Hello! I'm Echo. How can I help you?"})
            render_messages()
            refresh_history()
            if is_mobile[0]:
                sidebar_open[0] = False
            render_layout()

        message_input = ft.TextField(
            hint_text="Message Echo...",
            expand=True,
            border_radius=18,
            bgcolor="#393432",
            border_color="#51403A",
            focused_border_color="#6B352A",
            hint_style=ft.TextStyle(color="#D9C6B5"),
            text_style=ft.TextStyle(color="#F5EEE5"),
            multiline=True,
            min_lines=1,
            max_lines=5,
        )
        send_button = ft.IconButton(
            icon=ft.Icons.ARROW_UPWARD,
            tooltip="Send message",
            bgcolor="#FFF1A6",
            icon_color="#6B352A",
            icon_size=22,
            disabled=True,
        )

        async def handle_send(e=None):
            prompt = (message_input.value or "").strip()
            if not prompt:
                return
            messages.append({"role": "user", "content": prompt})
            display_message(prompt, "user")
            message_input.value = ""
            send_button.disabled = True
            page.update()
            try:
                answer = await get_response(messages)
            except Exception as exc:
                logger.exception("Echo could not complete an AI response")
                answer = str(exc) if isinstance(exc, RuntimeError) else (
                    "I couldn't complete that request. Please try again."
                )
            messages.append({"role": "assistant", "content": answer})
            display_message(answer, "assistant")
            try:
                persist_active()
                refresh_history()
            except Exception:
                logger.exception("Echo could not save the conversation")
            send_button.disabled = False
            message_input.focus()
            page.update()

        def update_send_state(e=None):
            send_button.disabled = not bool((message_input.value or "").strip())
            send_button.update()

        message_input.on_change = update_send_state
        message_input.on_submit = handle_send
        send_button.on_click = handle_send

        def show_settings(e=None):
            active_view[0] = "settings"
            if is_mobile[0]:
                sidebar_open[0] = False
            render_layout()

        def logout(e=None):
            persist_active()
            page.session.set("echo_user_id", None)
            page.session.set("echo_user_email", None)
            show_auth()

        def build_sidebar():
            close_control = ft.IconButton(
                icon=ft.Icons.CLOSE if is_mobile[0] else ft.Icons.MENU_OPEN,
                tooltip="Close sidebar",
                icon_color="#F5EEE5",
                on_click=lambda e: toggle_sidebar(),
            )
            return ft.Container(
                width=270,
                bgcolor="#302723",
                padding=16,
                border_radius=16,
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text("Echo", size=26, weight=ft.FontWeight.BOLD, color="#FFF1A6"),
                                ft.Container(expand=True),
                                close_control,
                            ]
                        ),
                        ft.Button(
                            content="+  New chat",
                            bgcolor="#6B352A",
                            color="#FFF1A6",
                            on_click=start_new_chat,
                        ),
                        ft.Text("YOUR CHATS", size=11, color="#D9C6B5", weight=ft.FontWeight.BOLD),
                        history_column,
                        ft.Container(expand=True),
                        ft.Divider(color="#51403A"),
                        ft.TextButton(
                            content="Settings",
                            icon=ft.Icons.SETTINGS_OUTLINED,
                            style=ft.ButtonStyle(color="#F5EEE5"),
                            on_click=show_settings,
                        ),
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.ACCOUNT_CIRCLE_OUTLINED, color="#FFF1A6"),
                                ft.Column(
                                    controls=[
                                        ft.Text(user_email, size=12, color="#F5EEE5"),
                                        ft.Text("Echo account", size=11, color="#D9C6B5"),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.LOGOUT,
                                    tooltip="Log out",
                                    icon_color="#D9C6B5",
                                    on_click=logout,
                                ),
                            ]
                        ),
                    ],
                    expand=True,
                    spacing=12,
                ),
            )

        def build_chat_view():
            return ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.MENU,
                                tooltip="Open sidebar",
                                icon_color="#FFF1A6",
                                on_click=lambda e: toggle_sidebar(),
                            ),
                            ft.Text("Echo", size=22, weight=ft.FontWeight.BOLD, color="#FFF1A6"),
                            ft.Container(expand=True),
                            ft.IconButton(
                                icon=ft.Icons.ADD,
                                tooltip="New chat",
                                icon_color="#FFF1A6",
                                on_click=start_new_chat,
                            ),
                        ]
                    ),
                    ft.Container(
                        content=messages_column,
                        expand=True,
                        bgcolor="#393432",
                        padding=16,
                        border_radius=16,
                    ),
                    ft.Container(
                        content=ft.Row(
                            controls=[message_input, send_button],
                            vertical_alignment=ft.CrossAxisAlignment.END,
                            spacing=8,
                        ),
                        padding=ft.Padding(left=4, right=4, top=4, bottom=4),
                    ),
                    ft.Text("Listen. Think. Assist.", size=12, color="#D9C6B5"),
                ],
                expand=True,
                spacing=12,
            )

        def build_settings_view():
            return ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.MENU,
                                tooltip="Open sidebar",
                                icon_color="#FFF1A6",
                                on_click=lambda e: toggle_sidebar(),
                            ),
                            ft.Text("Settings", size=24, weight=ft.FontWeight.BOLD, color="#F5EEE5"),
                        ]
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text("Account", size=20, weight=ft.FontWeight.BOLD, color="#FFF1A6"),
                                ft.Text("Signed in as", color="#D9C6B5"),
                                ft.Text(user_email, color="#F5EEE5"),
                                ft.Divider(color="#51403A"),
                                ft.Text("Your conversations are saved to this account and are private to you.", color="#D9C6B5"),
                                ft.Button(
                                    content="Log out",
                                    icon=ft.Icons.LOGOUT,
                                    bgcolor="#6B352A",
                                    color="#FFF1A6",
                                    on_click=logout,
                                ),
                            ],
                            spacing=14,
                        ),
                        padding=24,
                        bgcolor="#302723",
                        border_radius=16,
                        width=560,
                    ),
                ],
                expand=True,
                spacing=20,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            )

        def toggle_sidebar():
            sidebar_open[0] = not sidebar_open[0]
            render_layout()

        def render_layout(e=None):
            is_mobile[0] = (page.width or 900) < 760
            page.controls.clear()
            content_view = build_settings_view() if active_view[0] == "settings" else build_chat_view()
            if is_mobile[0]:
                if sidebar_open[0]:
                    page.add(build_sidebar())
                else:
                    page.add(content_view)
            else:
                controls = []
                if sidebar_open[0]:
                    controls.append(build_sidebar())
                controls.append(content_view)
                page.add(
                    ft.Row(
                        controls=controls,
                        expand=True,
                        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                    )
                )
            page.update()

        page.on_resized = render_layout
        messages.append({"role": "assistant", "content": "Hello! I'm Echo. How can I help you?"})
        # Mount the page before updating nested controls.
        render_layout()
        refresh_history()
        render_messages()

    existing_user_id = page.session.get("echo_user_id")
    existing_email = page.session.get("echo_user_email")
    if existing_user_id and existing_email:
        show_app({"id": existing_user_id, "email": existing_email})
    else:
        show_auth()
