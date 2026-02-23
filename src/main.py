#!/usr/bin/env python3

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

import sys, json, requests, subprocess, random
from gi.repository import Gtk, Adw, GObject, Gio, Gdk, GdkPixbuf
from pathlib import Path
import gettext

# Localization
_ = gettext.gettext

# ARASAAC Categories with pictogram IDs
CATEGORIES = {
    'animals': {
        'name': _('Animals'),
        'icon': '🐶',
        'items': [
            {'word': 'dog', 'id': '2271'}, {'word': 'cat', 'id': '2096'},
            {'word': 'bird', 'id': '2014'}, {'word': 'fish', 'id': '2198'},
            {'word': 'horse', 'id': '2384'}, {'word': 'cow', 'id': '2116'},
            {'word': 'pig', 'id': '2558'}, {'word': 'chicken', 'id': '2105'},
            {'word': 'duck', 'id': '2160'}, {'word': 'rabbit', 'id': '2586'}
        ]
    },
    'food': {
        'name': _('Food'),
        'icon': '🍎',
        'items': [
            {'word': 'apple', 'id': '1959'}, {'word': 'banana', 'id': '1985'},
            {'word': 'bread', 'id': '2044'}, {'word': 'milk', 'id': '2486'},
            {'word': 'cheese', 'id': '2102'}, {'word': 'pizza', 'id': '2560'},
            {'word': 'cookie', 'id': '2112'}, {'word': 'sandwich', 'id': '2639'},
            {'word': 'orange', 'id': '2530'}, {'word': 'cake', 'id': '2084'}
        ]
    },
    'jobs': {
        'name': _('Jobs'),
        'icon': '👨‍🚒',
        'items': [
            {'word': 'doctor', 'id': '2155'}, {'word': 'teacher', 'id': '2722'},
            {'word': 'police', 'id': '2563'}, {'word': 'firefighter', 'id': '2191'},
            {'word': 'cook', 'id': '2111'}, {'word': 'nurse', 'id': '2512'},
            {'word': 'farmer', 'id': '2183'}, {'word': 'pilot', 'id': '2559'},
            {'word': 'builder', 'id': '2062'}, {'word': 'artist', 'id': '1968'}
        ]
    },
    'actions': {
        'name': _('Actions'),
        'icon': '🏃',
        'items': [
            {'word': 'run', 'id': '2628'}, {'word': 'jump', 'id': '2413'},
            {'word': 'walk', 'id': '2804'}, {'word': 'sit', 'id': '2687'},
            {'word': 'eat', 'id': '2166'}, {'word': 'drink', 'id': '2158'},
            {'word': 'sleep', 'id': '2695'}, {'word': 'play', 'id': '2561'},
            {'word': 'read', 'id': '2602'}, {'word': 'write', 'id': '2829'}
        ]
    },
    'emotions': {
        'name': _('Emotions'),
        'icon': '😊',
        'items': [
            {'word': 'happy', 'id': '2349'}, {'word': 'sad', 'id': '2632'},
            {'word': 'angry', 'id': '1956'}, {'word': 'surprised', 'id': '2715'},
            {'word': 'scared', 'id': '2649'}, {'word': 'excited', 'id': '2178'},
            {'word': 'tired', 'id': '2743'}, {'word': 'confused', 'id': '2109'},
            {'word': 'proud', 'id': '2578'}, {'word': 'calm', 'id': '2087'}
        ]
    }
}

class SoundPlayer:
    @staticmethod
    def play_success():
        try:
            subprocess.Popen(['play', '-n', 'synth', '0.5', 'sine', '800'])
        except: pass
    
    @staticmethod
    def play_error():
        try:
            subprocess.Popen(['play', '-n', 'synth', '0.3', 'sine', '400'])
        except: pass
    
    @staticmethod
    def play_celebration():
        try:
            subprocess.Popen(['play', '-n', 'synth', '1.0', 'sine', '523,659,784'])
        except: pass

class TTSManager:
    def speak(self, text):
        try:
            subprocess.Popen(['espeak-ng', text])
        except: pass

class QuizWidget(Gtk.Box):
    def __init__(self, category_data, difficulty, tts):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        self.items = category_data['items']
        self.difficulty = difficulty  # 'easy', 'medium', 'hard'
        self.tts = tts
        self.current_item = None
        self.score = 0
        self.questions = 0
        self.max_questions = 10
        
        self._setup_ui()
        self._next_question()
    
    def _setup_ui(self):
        # Progress bar
        self.progress = Gtk.ProgressBar()
        self.progress.set_show_text(True)
        self.append(self.progress)
        
        # Audio instruction
        audio_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        audio_box.set_halign(Gtk.Align.CENTER)
        self.append(audio_box)
        
        audio_icon = Gtk.Label()
        audio_icon.set_markup("<span size='32000'>🔊</span>")
        audio_box.append(audio_icon)
        
        self.audio_label = Gtk.Label()
        self.audio_label.add_css_class("audio-prompt")
        audio_box.append(self.audio_label)
        
        # Picture grid
        self.picture_grid = Gtk.FlowBox()
        self.picture_grid.set_selection_mode(Gtk.SelectionMode.NONE)
        self.picture_grid.set_max_children_per_line(2)
        self.picture_grid.set_homogeneous(True)
        self.picture_grid.set_halign(Gtk.Align.CENTER)
        self.append(self.picture_grid)
        
        # Next button
        self.next_button = Gtk.Button.new_with_label(_("Next Question"))
        self.next_button.set_size_request(-1, 60)
        self.next_button.add_css_class("suggested-action")
        self.next_button.connect('clicked', lambda b: self._next_question())
        self.next_button.set_visible(False)
        self.append(self.next_button)
    
    def _next_question(self):
        if self.questions >= self.max_questions:
            self._show_results()
            return
        
        self.questions += 1
        self.current_item = random.choice(self.items)
        
        # Update progress
        self.progress.set_fraction((self.questions - 1) / self.max_questions)
        self.progress.set_text(f"{_('Question')} {self.questions}/{self.max_questions}")
        
        # Set audio prompt
        self.audio_label.set_markup(f"<span size='24000' weight='bold'>{_('Find:')} {self.current_item['word'].title()}</span>")
        self.tts.speak(f"Find {self.current_item['word']}")
        
        # Clear grid
        child = self.picture_grid.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.picture_grid.remove(child)
            child = next_child
        
        # Create choices
        num_choices = 2 if self.difficulty == 'easy' else 4
        choices = [self.current_item]
        wrong_choices = [item for item in self.items if item != self.current_item]
        choices.extend(random.sample(wrong_choices, min(num_choices - 1, len(wrong_choices))))
        random.shuffle(choices)
        
        # Add picture buttons
        for choice in choices:
            button = self._create_picture_button(choice)
            self.picture_grid.append(button)
        
        self.next_button.set_visible(False)
    
    def _create_picture_button(self, item):
        button = Gtk.Button()
        button.set_size_request(200, 200)
        button.add_css_class("picture-choice")
        
        image = Gtk.Image()
        image.set_size_request(150, 150)
        
        # Load ARASAAC image
        url = f"https://static.arasaac.org/pictograms/{item['id']}/{item['id']}_500.png"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                loader = GdkPixbuf.PixbufLoader()
                loader.write(response.content)
                loader.close()
                pixbuf = loader.get_pixbuf()
                scaled = pixbuf.scale_simple(150, 150, GdkPixbuf.InterpType.BILINEAR)
                image.set_from_pixbuf(scaled)
        except:
            image.set_from_icon_name("image-x-generic")
        
        button.set_child(image)
        button.item_data = item
        button.connect('clicked', self._on_answer)
        return button
    
    def _on_answer(self, button):
        correct = button.item_data == self.current_item
        
        # Disable all buttons
        child = self.picture_grid.get_first_child()
        while child:
            child.get_child().set_sensitive(False)
            child = child.get_next_sibling()
        
        if correct:
            button.add_css_class("correct")
            SoundPlayer.play_success()
            self.score += 1
        else:
            button.add_css_class("wrong")
            # Highlight correct answer
            child = self.picture_grid.get_first_child()
            while child:
                btn = child.get_child()
                if btn.item_data == self.current_item:
                    btn.add_css_class("correct")
                    break
                child = child.get_next_sibling()
            SoundPlayer.play_error()
        
        self.next_button.set_visible(True)
    
    def _show_results(self):
        child = self.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.remove(child)
            child = next_child
        
        results_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        results_box.set_halign(Gtk.Align.CENTER)
        results_box.set_valign(Gtk.Align.CENTER)
        
        percentage = (self.score / self.max_questions) * 100
        
        if percentage >= 90:
            emoji, message = "🏆", _("Fantastic! You're amazing!")
        elif percentage >= 70:
            emoji, message = "🌟", _("Great job! Keep it up!")
        elif percentage >= 50:
            emoji, message = "👍", _("Good work! Practice more!")
        else:
            emoji, message = "⭐", _("Keep trying! You can do it!")
        
        trophy = Gtk.Label()
        trophy.set_markup(f"<span size='80000'>{emoji}</span>")
        results_box.append(trophy)
        
        score = Gtk.Label()
        score.set_markup(f"<span size='32000' weight='bold'>{self.score}/{self.max_questions} {_('Correct')}</span>")
        results_box.append(score)
        
        msg = Gtk.Label()
        msg.set_markup(f"<span size='20000'>{message}</span>")
        results_box.append(msg)
        
        self.append(results_box)
        SoundPlayer.play_celebration() if percentage >= 70 else SoundPlayer.play_success()

class PictureQuizWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title(_("Picture Quiz"))
        self.set_default_size(800, 700)
        self.tts = TTSManager()
        self._setup_ui()
    
    def _setup_ui(self):
        header = Adw.HeaderBar()
        self.set_titlebar(header)
        
        self.stack = Adw.ViewStack()
        self.set_content(self.stack)
        
        self._show_category_selection()
    
    def _show_category_selection(self):
        self.stack.remove_all()
        
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=30)
        main_box.set_margin_start(40)
        main_box.set_margin_end(40)
        main_box.set_margin_top(40)
        main_box.set_margin_bottom(40)
        
        title = Gtk.Label()
        title.set_markup(f"<span size='40000' weight='bold'>{_('Picture Quiz!')}</span>")
        title.add_css_class("title-1")
        main_box.append(title)
        
        subtitle = Gtk.Label()
        subtitle.set_markup(f"<span size='18000'>{_('Listen and find the right picture!')}</span>")
        main_box.append(subtitle)
        
        # Categories
        flow = Gtk.FlowBox()
        flow.set_selection_mode(Gtk.SelectionMode.NONE)
        flow.set_max_children_per_line(3)
        flow.set_homogeneous(True)
        main_box.append(flow)
        
        for cat_id, cat_data in CATEGORIES.items():
            button = Gtk.Button()
            button.set_size_request(200, 150)
            button.add_css_class("category-button")
            
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            
            icon = Gtk.Label()
            icon.set_markup(f"<span size='48000'>{cat_data['icon']}</span>")
            box.append(icon)
            
            name = Gtk.Label()
            name.set_markup(f"<span size='20000' weight='bold'>{cat_data['name']}</span>")
            box.append(name)
            
            button.set_child(box)
            button.cat_id = cat_id
            button.connect('clicked', self._on_category_selected)
            flow.append(button)
        
        page = Adw.ViewStackPage()
        page.set_child(main_box)
        self.stack.add_page(page)
    
    def _on_category_selected(self, button):
        cat_id = button.cat_id
        self._show_difficulty_selection(cat_id)
    
    def _show_difficulty_selection(self, cat_id):
        cat_data = CATEGORIES[cat_id]
        
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=30)
        main_box.set_margin_start(40)
        main_box.set_margin_end(40)
        main_box.set_margin_top(40)
        main_box.set_margin_bottom(40)
        
        back = Gtk.Button.new_with_label("← " + _("Back"))
        back.connect('clicked', lambda b: self._show_category_selection())
        main_box.append(back)
        
        title = Gtk.Label()
        title.set_markup(f"<span size='32000' weight='bold'>{cat_data['name']} - {_('Choose Difficulty')}</span>")
        main_box.append(title)
        
        # Difficulty buttons
        diff_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        diff_box.set_halign(Gtk.Align.CENTER)
        main_box.append(diff_box)
        
        for diff, desc in [('easy', _('2 pictures')), ('medium', _('4 pictures'))]:
            btn = Gtk.Button()
            btn.set_size_request(200, 100)
            btn.add_css_class("difficulty-button")
            
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            
            label = Gtk.Label()
            label.set_markup(f"<span size='18000' weight='bold'>{diff.title()}</span>")
            box.append(label)
            
            desc_label = Gtk.Label()
            desc_label.set_markup(f"<span size='14000'>{desc}</span>")
            box.append(desc_label)
            
            btn.set_child(box)
            btn.difficulty = diff
            btn.cat_id = cat_id
            btn.connect('clicked', self._start_quiz)
            diff_box.append(btn)
        
        page = Adw.ViewStackPage()
        page.set_child(main_box)
        self.stack.add_page(page)
    
    def _start_quiz(self, button):
        cat_id = button.cat_id
        difficulty = button.difficulty
        cat_data = CATEGORIES[cat_id]
        
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        main_box.set_margin_start(20)
        main_box.set_margin_end(20)
        main_box.set_margin_top(20)
        main_box.set_margin_bottom(20)
        
        back = Gtk.Button.new_with_label("← " + _("Back"))
        back.connect('clicked', lambda b: self._show_difficulty_selection(cat_id))
        main_box.append(back)
        
        quiz = QuizWidget(cat_data, difficulty, self.tts)
        main_box.append(quiz)
        
        page = Adw.ViewStackPage()
        page.set_child(main_box)
        self.stack.add_page(page)

class PictureQuizApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.example.bildquiz")
        self.connect("activate", self._on_activate)
    
    def _on_activate(self, app):
        window = PictureQuizWindow(self)
        window.present()
        self._load_css()
    
    def _load_css(self):
        css = """
        * { font-size: 16px; font-weight: 500; }
        .title-1 { font-size: 40px; font-weight: 700; color: #1976D2; }
        button { font-size: 18px; font-weight: 600; min-height: 60px; }
        .category-button { background: linear-gradient(45deg, #E8F5E8, #C8E6C9); border: 3px solid #4CAF50; }
        .difficulty-button { background: linear-gradient(45deg, #FFF3E0, #FFE0B2); border: 3px solid #FF9800; }
        .picture-choice { background: #F5F5F5; border: 3px solid #9E9E9E; }
        .correct { background: #C8E6C9 !important; border-color: #4CAF50 !important; }
        .wrong { background: #FFCDD2 !important; border-color: #F44336 !important; }
        .audio-prompt { font-size: 24px; font-weight: 600; color: #1976D2; }
        """
        
        provider = Gtk.CssProvider()
        provider.load_from_data(css.encode())
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

def main():
    app = PictureQuizApp()
    app.run(sys.argv)

if __name__ == "__main__":
    main()