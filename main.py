import ast
import math
from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView

Window.clearcolor = (0.06, 0.07, 0.11, 1)

class SafeCalculator:
    def __init__(self):
        self.names = {
            "sin": lambda x: math.sin(math.radians(x)),
            "cos": lambda x: math.cos(math.radians(x)),
            "tan": lambda x: math.tan(math.radians(x)),
            "sqrt": math.sqrt,
            "log": math.log10, "ln": math.log,
            "pi": math.pi, "e": math.e,
            "abs": abs, "round": round,
            "factorial": lambda x: math.factorial(int(x)),
            "floor": math.floor, "ceil": math.ceil
        }
        self.ops = {
            ast.Add: lambda a,b: a+b,
            ast.Sub: lambda a,b: a-b,
            ast.Mult: lambda a,b: a*b,
            ast.Div: lambda a,b: a/b,
            ast.Pow: lambda a,b: a**b,
            ast.Mod: lambda a,b: a%b,
            ast.USub: lambda a: -a,
            ast.UAdd: lambda a: a
        }

    def calc_node(self, node):
        if isinstance(node, ast.Expression):
            return self.calc_node(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int,float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self.ops:
            return self.ops[type(node.op)](
                self.calc_node(node.left), self.calc_node(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in self.ops:
            return self.ops[type(node.op)](self.calc_node(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fn = self.names.get(node.func.id)
            if fn:
                return fn(*[self.calc_node(x) for x in node.args])
        if isinstance(node, ast.Name) and node.id in self.names:
            return self.names[node.id]
        raise ValueError("Invalid expression")

    def evaluate(self, expression):
        expression = expression.replace("×", "*").replace("÷", "/")
        tree = ast.parse(expression, mode="eval")
        result = self.calc_node(tree)
        if isinstance(result, float) and not math.isfinite(result):
            raise ValueError("Invalid result")
        return result

class PremiumCalculator(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(12),
                         spacing=dp(8), **kwargs)
        self.engine = SafeCalculator()
        self.history = []
        self.memory = 0
        self.dark = True

        self.header = Label(
            text="[b]SMART CALCULATOR[/b]  [color=55D6BE]PRO[/color]",
            markup=True, font_size="22sp",
            size_hint_y=None, height=dp(48))
        self.add_widget(self.header)

        self.display = TextInput(
            text="", hint_text="Enter calculation...",
            multiline=False, font_size="32sp",
            size_hint_y=None, height=dp(75),
            halign="right", padding=dp(15),
            background_color=(0.12,0.14,0.20,1),
            foreground_color=(1,1,1,1),
            cursor_color=(0.3,0.9,0.8,1))
        self.add_widget(self.display)

        self.result = Label(
            text="Ready", font_size="18sp",
            color=(0.35,0.85,0.75,1),
            size_hint_y=None, height=dp(35),
            halign="right")
        self.add_widget(self.result)

        tools = GridLayout(cols=4, spacing=dp(5),
                           size_hint_y=None, height=dp(45))
        for name, action in [
            ("HISTORY", self.show_history),
            ("TOOLS", self.show_tools),
            ("THEME", self.toggle_theme),
            ("CLEAR", self.clear)
        ]:
            tools.add_widget(self.make_button(name, action, special=True))
        self.add_widget(tools)

        scroll = ScrollView()
        grid = GridLayout(cols=4, spacing=dp(7),
                          size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        buttons = [
            "sin(", "cos(", "tan(", "sqrt(",
            "7", "8", "9", "÷",
            "4", "5", "6", "×",
            "1", "2", "3", "-",
            "0", ".", "%", "+",
            "(", ")", "pi", "e",
            "log(", "ln(", "^", "!",
            "M+", "MR", "MC", "DEL"
        ]

        for item in buttons:
            grid.add_widget(
                self.make_button(item,
                                 lambda x=item: self.press(x)))
        scroll.add_widget(grid)
        self.add_widget(scroll)

        equal = self.make_button("=", self.calculate, special=True)
        equal.height = dp(65)
        equal.font_size = "26sp"
        self.add_widget(equal)

        self.add_widget(Label(
            text="Premium Edition • Calculator",
            size_hint_y=None, height=dp(25),
            color=(0.55,0.58,0.65,1), font_size="12sp"))

    def make_button(self, text, action, special=False):
        b = Button(
            text=text, font_size="17sp",
            bold=True,
            background_normal="",
            background_color=(
                (0.12,0.55,0.52,1) if special
                else (0.16,0.19,0.27,1)),
            color=(1,1,1,1),
            size_hint_y=None, height=dp(55))
        b.bind(on_release=lambda instance: action())
        return b

    def press(self, value):
        if value == "DEL":
            self.display.text = self.display.text[:-1]
        elif value == "%":
            try:
                answer = self.engine.evaluate(
                    self.display.text.replace("^", "**")) / 100
                self.display.text = f"{answer:g}"
                self.result.text = "= " + self.display.text
            except Exception:
                self.result.text = "Invalid value"
        elif value == "M+":
            try:
                self.memory += float(self.engine.evaluate(self.display.text))
                self.result.text = "Saved to memory"
            except Exception:
                self.result.text = "Invalid value"
        elif value == "MR":
            self.display.text += f"{self.memory:g}"
        elif value == "MC":
            self.memory = 0
            self.result.text = "Memory cleared"
        elif value == "!":
            self.display.text += "factorial("
        else:
            self.display.text += value

    def calculate(self):
        try:
            expression = self.display.text.replace("^", "**")
            if not expression.strip():
                return
            answer = self.engine.evaluate(expression)
            shown = f"{answer:g}" if isinstance(answer, float) else str(answer)
            self.result.text = "= " + shown
            self.history.append(expression + " = " + shown)
        except ZeroDivisionError:
            self.result.text = "Cannot divide by zero"
        except Exception:
            self.result.text = "Invalid calculation"

    def clear(self):
        self.display.text = ""
        self.result.text = "Ready"

    def show_history(self):
        content = BoxLayout(orientation="vertical", spacing=dp(8))
        view = ScrollView()
        listing = Label(
            text="\n".join(self.history[-40:]) or "No history yet",
            size_hint_y=None, halign="left", valign="top")
        listing.bind(texture_size=listing.setter("size"))
        view.add_widget(listing)
        content.add_widget(view)
        close = Button(text="CLOSE", size_hint_y=None, height=dp(45))
        content.add_widget(close)
        popup = Popup(title="Calculation History",
                      content=content, size_hint=(0.9,0.8))
        close.bind(on_release=popup.dismiss)
        popup.open()

    def show_tools(self):
        items = [
            ("Percentage", self.percentage),
            ("Discount", self.discount),
            ("Profit / Loss", self.profit_loss),
            ("Average", self.average),
            ("Prime Checker", self.prime),
            ("Temperature Converter", self.temperature),
            ("Power Calculator", self.power),
            ("Date Difference", self.date_difference)
        ]
        content = BoxLayout(orientation="vertical", spacing=dp(5))
        scroll = ScrollView()
        grid = GridLayout(cols=1, spacing=dp(5),
                          size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        popup = Popup(title="Calculator Tools",
                      content=content, size_hint=(0.9,0.85))
        for title, fn in items:
            b = Button(text=title, size_hint_y=None, height=dp(48))
            b.bind(on_release=lambda btn, f=fn: (popup.dismiss(), f()))
            grid.add_widget(b)
        scroll.add_widget(grid)
        content.add_widget(scroll)
        popup.open()

    def ask_values(self, title, fields, callback):
        box = BoxLayout(orientation="vertical", padding=dp(10),
                        spacing=dp(8))
        inputs = []
        for hint in fields:
            field = TextInput(hint_text=hint, multiline=False,
                              size_hint_y=None, height=dp(45))
            inputs.append(field)
            box.add_widget(field)
        answer = Label(text="", size_hint_y=None, height=dp(40))
        box.add_widget(answer)
        row = BoxLayout(size_hint_y=None, height=dp(45))
        popup = Popup(title=title, content=box, size_hint=(0.9,0.65))
        go = Button(text="CALCULATE")
        close = Button(text="CLOSE")
        row.add_widget(go)
        row.add_widget(close)
        box.add_widget(row)

        def run(*args):
            try:
                vals = [float(x.text) for x in inputs]
                answer.text = str(callback(*vals))
            except Exception:
                answer.text = "Please enter valid numbers"

        go.bind(on_release=run)
        close.bind(on_release=popup.dismiss)
        popup.open()

    def percentage(self):
        self.ask_values("Percentage", ["Value", "Percent"],
                        lambda a,b: a*b/100)

    def discount(self):
        self.ask_values("Discount", ["Original price", "Discount %"],
                        lambda a,b: f"Final price: {a-a*b/100:g}")

    def profit_loss(self):
        self.ask_values("Profit / Loss", ["Cost price", "Selling price"],
                        lambda a,b: f"Profit: {b-a:g}" if b>=a
                        else f"Loss: {a-b:g}")

    def average(self):
        self.ask_values("Average", ["Number 1", "Number 2", "Number 3"],
                        lambda a,b,c: (a+b+c)/3)

    def prime(self):
        self.ask_values("Prime Checker", ["Enter whole number"],
                        lambda n: "Prime" if n>1 and n.is_integer()
                        and all(int(n)%i for i in range(2,int(n**0.5)+1))
                        else "Not prime")

    def temperature(self):
        self.ask_values("Celsius to Fahrenheit", ["Celsius"],
                        lambda c: f"{c*9/5+32:g} °F")

    def power(self):
        self.ask_values("Power", ["Base", "Exponent"],
                        lambda a,b: a**b)

    def date_difference(self):
        self.ask_values("Date Difference (days)", ["Year 1", "Year 2"],
                        lambda a,b: f"{abs(b-a):g} years apart")

    def toggle_theme(self):
        self.dark = not self.dark
        Window.clearcolor = (
            (0.06,0.07,0.11,1) if self.dark
            else (0.88,0.91,0.96,1))
        self.result.text = "Dark theme" if self.dark else "Light theme"

class SmartCalculatorApp(App):
    title = "Smart Calculator Premium"

    def build(self):
        return PremiumCalculator()

if __name__ == "__main__":
    SmartCalculatorApp().run()
