import flet as ft
# Importa o arquivo de dados. Certifique-se de que database.py está na mesma pasta.
import database 

# Não precisamos de constantes HEX se usarmos ft.colors diretamente

# --- 3. TELA DO QUIZ (QuizView) ---
class QuizView(ft.View):
    def __init__(self, page: ft.Page, island_data: dict):
        self.page = page
        self.island_data = island_data
        
        # Carrega as questões do banco de dados 
        # Tenta buscar as questões; se falhar (ex: database.py não está no local), usa lista vazia
        try:
            self.questions = database.get_quiz_questions(island_data["id"])
        except Exception:
            self.questions = []
            
        self.question_index = 0
        self.score = 0
        self.user_answers = {}
        
        # Elementos de UI
        self.result_message = ft.Text("", visible=False)
        self.question_card = self._create_current_question_card()
        
        super().__init__(
            route=f"/quiz/{island_data['id']}", 
            scroll=ft.ScrollMode.ADAPTIVE,
            controls=[
                ft.AppBar(
                    title=ft.Text(f"📚 Ilha: {island_data['nome']}", color=ft.colors.WHITE), 
                    bgcolor=ft.colors.DEEP_PURPLE_700,
                    leading=ft.IconButton(ft.icons.ARROW_BACK, on_click=lambda e: page.go("/main"), tooltip="Voltar para a seleção")
                ),
                ft.Container(
                    padding=20,
                    content=ft.Column(
                        controls=[
                            ft.Text(f"Bem-vindo(a) à {island_data['nome']}!", size=24, weight=ft.FontWeight.BOLD),
                            ft.Text(island_data['descricao'], size=16, color=ft.colors.BLACK54),
                            ft.Divider(height=10, color=ft.colors.BLUE_GREY_100),
                            ft.Text(f"Total de Questões: {len(self.questions)}", size=18, weight=ft.FontWeight.SEMIBOLD),
                            self.result_message,
                            self.question_card, 
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.START,
                        expand=True,
                    )
                )
            ]
        )

    def _create_current_question_card(self):
        """Cria o card Flet para a questão atual ou o card de resultados."""
        
        if not self.questions:
            return ft.Card(content=ft.Container(padding=15, content=ft.Text("Nenhuma questão encontrada para este nível.")))
        
        if self.question_index >= len(self.questions):
            return self._create_results_card()
            
        question = self.questions[self.question_index]
        
        options = [
            ("A", question['alternativa_a']),
            ("B", question['alternativa_b']),
            ("C", question['alternativa_c']),
            ("D", question['alternativa_d']),
        ]
        
        # Cria os botões de opção
        option_buttons = [
            ft.Container(
                content=ft.ElevatedButton(
                    text=f"{label}: {text}",
                    on_click=lambda e, key=label: self._answer_question(e, key),
                    width=400,
                    height=50,
                    style=ft.ButtonStyle(
                        bgcolor=ft.colors.BLUE_GREY_100,
                        color=ft.colors.INDIGO_900,
                        shape=ft.RoundedRectangleBorder(radius=8)
                    )
                ),
                padding=ft.padding.only(bottom=5)
            ) for label, text in options
        ]

        return ft.Card(
            elevation=10,
            color=ft.colors.WHITE,
            content=ft.Container(
                padding=20,
                width=500,
                content=ft.Column([
                    ft.Text(f"Questão {self.question_index + 1} de {len(self.questions)}", color=ft.colors.DEEP_PURPLE_400, weight=ft.FontWeight.BOLD),
                    ft.Divider(height=5),
                    ft.Text(question['enunciado'], size=18, weight=ft.FontWeight.SEMIBOLD),
                    ft.Container(height=10),
                    *option_buttons
                ])
            )
        )

    def _answer_question(self, e, selected_option):
        """Processa a resposta do usuário e avança."""
        current_question = self.questions[self.question_index]
        correct_answer = current_question['resposta_certa']
        
        is_correct = (selected_option == correct_answer)
        if is_correct:
            self.score += 1

        self.user_answers[self.question_index] = {
            'selected': selected_option,
            'correct': correct_answer,
            'is_correct': is_correct
        }

        self.question_index += 1
        
        # Atualiza a interface, substituindo o card da questão
        # O elemento na posição [-1] do controls do Column é o card da questão/resultado
        self.controls[1].content.controls[-1] = self._create_current_question_card() 
        self.page.update()

    def _create_results_card(self):
        """Cria o card de resultados finais."""
        percentage = (self.score / len(self.questions)) * 100 if len(self.questions) > 0 else 0
        
        if percentage >= 70:
            result_text = "Parabéns! Ilha Concluída!"
            color = ft.colors.INDIGO_700
            icon = ft.icons.EMOJI_EVENTS
        else:
            result_text = "Você quase conseguiu! Tente novamente."
            color = ft.colors.RED_700
            icon = ft.icons.REFRESH
            
        self.result_message.value = f"Sua pontuação final: {self.score} de {len(self.questions)} ({percentage:.0f}%)"
        self.result_message.color = color
        self.result_message.visible = True
        
        return ft.Card(
            elevation=10,
            content=ft.Container(
                padding=20,
                content=ft.Column([
                    ft.Row([
                        ft.Icon(icon, size=30, color=color),
                        ft.Text(result_text, size=22, weight=ft.FontWeight.BOLD, color=color),
                    ], alignment=ft.MainAxisAlignment.CENTER),
                    ft.Divider(),
                    ft.Text(f"Acertos: {self.score}", size=16),
                    ft.Text(f"Erros: {len(self.questions) - self.score}", size=16),
                    ft.Container(height=10),
                    ft.ElevatedButton(
                        text="VOLTAR ÀS ILHAS",
                        on_click=lambda e: self.page.go("/main"),
                        icon=ft.icons.MAP,
                        bgcolor=ft.colors.DEEP_PURPLE_700,
                        color=ft.colors.WHITE
                    )
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            )
        )


# --- 1. TELA PRINCIPAL (MainView - Mostra as Ilhas) ---
class MainView(ft.View):
    def __init__(self, page: ft.Page):
        self.page = page
        
        self.list_view_controls = ft.ListView(
            expand=1,
            spacing=10,
            padding=20,
            controls=[]
        )
        
        super().__init__(
            route="/main", 
            horizontal_alignment=ft.CrossAxisAlignment.START,
            vertical_alignment=ft.MainAxisAlignment.START,
            controls=[
                ft.AppBar(title=ft.Text("🌍 BOOKVERSE | Seleção de Ilha", color=ft.colors.WHITE), bgcolor=ft.colors.DEEP_PURPLE_700),
                
                ft.Container(
                    padding=ft.padding.only(left=20, top=10),
                    content=ft.Text("Bem-vindo(a)! Escolha uma jornada:", size=18, weight=ft.FontWeight.BOLD)
                ),
                
                self.list_view_controls,
            ]
        )
        
        self._load_islands()

    def _load_islands(self):
        """Carrega as ilhas do banco de dados e cria os cards na UI."""
        try:
            islands = database.get_islands() 
            self.list_view_controls.controls.clear()
            
            if not islands:
                self.list_view_controls.controls.append(
                    ft.Text("Nenhuma ilha encontrada. Verifique seu database.py.", color=ft.colors.RED_500)
                )
            
            for island in islands:
                # Função de navegação que leva à tela do quiz
                def go_to_quiz(e, island_data=island):
                    # Adiciona a view do Quiz e navega para ela
                    self.page.views.append(QuizView(self.page, island_data))
                    self.page.go(f"/quiz/{island['id']}")
                    self.page.update()

                card_control = ft.Card(
                    elevation=8,
                    content=ft.Container(
                        padding=15,
                        border_radius=10,
                        ink=True,
                        on_click=go_to_quiz, 
                        content=ft.Column(
                            [
                                ft.Row([
                                    ft.Icon(ft.icons.MAP, color=ft.colors.INDIGO_700, size=24),
                                    ft.Text(island['nome'], size=20, weight=ft.FontWeight.BOLD, color=ft.colors.INDIGO_900),
                                ]),
                                ft.Text(island['descricao'], size=14, color=ft.colors.BLACK87),
                                ft.TextButton(
                                    text="COMEÇAR JORNADA",
                                    icon=ft.icons.PLAY_ARROW_ROUNDED,
                                    style=ft.ButtonStyle(color=ft.colors.DEEP_PURPLE_400),
                                    on_click=go_to_quiz,
                                )
                            ],
                            spacing=5
                        )
                    )
                )
                self.list_view_controls.controls.append(card_control)

            self.page.update()

        except Exception as e:
            error_msg = f"Erro ao carregar ilhas: {e}. Verifique a conexão com o banco de dados."
            self.list_view_controls.controls.append(ft.Text(error_msg, color=ft.colors.RED_700))
            print(error_msg)
            self.page.update()

# 2. Tela de Login (LoginView)
class LoginView(ft.View):
    def __init__(self, page: ft.Page):
        self.page = page
        
        self.email_field = ft.TextField(label="E-mail", icon=ft.icons.EMAIL, width=300)
        self.password_field = ft.TextField(label="Senha", icon=ft.icons.LOCK, password=True, can_reveal_password=True, width=300)
        self.error_message = ft.Text("", color=ft.colors.RED_500, visible=False)

        super().__init__(
            route="/login", 
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=350,
                    padding=30,
                    border_radius=15,
                    bgcolor=ft.colors.WHITE,
                    shadow=ft.BoxShadow(
                        spread_radius=1,
                        blur_radius=10,
                        color=ft.colors.BLACK54, 
                        offset=ft.Offset(0, 0),
                        blur_style=ft.ShadowBlurStyle.OUTER,
                    ),
                    content=ft.Column(
                        controls=[
                            ft.Text("BOOKVERSE", size=30, weight=ft.FontWeight.BOLD, color=ft.colors.DEEP_PURPLE_700),
                            ft.Text("Acesse sua jornada (Use: teste@bookverse.com / 123)", size=14, color=ft.colors.BLACK54),
                            ft.Divider(height=20),

                            self.email_field,
                            self.password_field,
                            self.error_message, 

                            ft.Container(height=10),

                            ft.ElevatedButton(
                                text="ENTRAR",
                                on_click=lambda e: self.login_button_click(),
                                width=300,
                                height=40,
                                bgcolor=ft.colors.DEEP_PURPLE_400,
                                color=ft.colors.WHITE,
                            ),
                            ft.TextButton(
                                text="Não tem conta? Cadastre-se",
                                style=ft.ButtonStyle(color=ft.colors.BLUE_GREY_400),
                                on_click=lambda e: print("Navegar para Cadastro (Funcionalidade futura)"),
                            )
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=15
                    )
                )
            ]
        )
    
    def login_button_click(self):
        email = self.email_field.value
        password = self.password_field.value
        
        # Tenta autenticar
        user = None
        try:
            user = database.authenticate_user(email, password)
        except Exception as e:
            print(f"Erro de DB na autenticação: {e}")
            self.error_message.value = "Erro no banco de dados. Verifique o console."
            self.error_message.visible = True
            self.page.update()
            return

        if user:
            self.error_message.visible = False
            self.page.update()
            self.page.go("/main") # Navega se a autenticação for bem-sucedida
        else:
            self.error_message.value = "Credenciais inválidas. Tente novamente."
            self.error_message.visible = True
            self.page.update()


# --- FUNÇÃO PRINCIPAL DO FLET (main) ---
def main(page: ft.Page):
    # 1. Configurações Iniciais da Janela
    page.title = "BOOKVERSE - Seu App de Quiz"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.colors.BLUE_GREY_50 
    page.update()
    
    # 2. Inicializa o banco de dados e insere dados de demonstração (se não existirem)
    try:
        database.init_db()
    except Exception as e:
        print(f"ERRO CRÍTICO AO INICIALIZAR DB: {e}. Verifique se database.py está correto.")

    # 3. Função de Roteamento (Decide qual tela mostrar)
    def route_change(route):
        page.views.clear()
        
        if page.route == "/login" or page.route == "/":
            page.views.append(LoginView(page))
        
        elif page.route == "/main":
            page.views.append(MainView(page))
        
        elif page.route.startswith("/quiz/"):
            try:
                # Extrai o ID da ilha da rota
                island_id = int(page.route.split("/")[-1])
                islands = database.get_islands()
                # Busca os dados da ilha
                island_data = next((i for i in islands if i.get('id') == island_id), None)

                if island_data:
                    # Adiciona a view do quiz, passando os dados da ilha
                    page.views.append(QuizView(page, island_data))
                else:
                    page.go("/main") # Volta se o ID for inválido

            except (ValueError, IndexError):
                page.go("/main")

        page.update()

    # 4. Configura o que acontece ao clicar no botão "voltar"
    def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    
    # 5. Começa o aplicativo indo para a tela de login
    page.go("/login")

# Inicia o Aplicativo Flet
if __name__ == "__main__":
    ft.app(target=main)
