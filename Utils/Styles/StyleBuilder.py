#Aici sunt instructiunile de css pentru styling - specific intr-o variabila stilurile dorite pt anumite widget-uri
#si dupa in main pasez variabila corespunzatoare cu setStyleSheet()
from abc import ABC, abstractmethod

class StyleBuilder(ABC):
    """Abstract base class for style builders"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset the builder to start fresh"""
        self._style = {}
    
    @abstractmethod
    def build(self):
        """Build and return the final style string"""
        pass
    
    def _convert_to_css(self, selector, properties):
        """Convert properties dict to CSS string"""
        if not properties:
            return ""
        
        css_properties = []
        for prop, value in properties.items():
            css_properties.append(f"    {prop}: {value};")
        
        if selector:
            return f"{selector} {{\n" + "\n".join(css_properties) + "\n}"
        else:
            return "\n".join(css_properties)

class QtStyleBuilder(StyleBuilder):
    """Concrete builder for Qt stylesheets"""
    
    def __init__(self):
        super().__init__()
    
    def reset(self):
        self._style = {}
        return self
    
    # Background methods
    def background_color(self, color):
        if 'background' not in self._style:
            self._style['background'] = {}
        self._style['background']['background-color'] = color
        return self
    
    def background_gradient(self, start_color, end_color, direction="vertical"):
        if 'background' not in self._style:
            self._style['background'] = {}
        
        if direction == "vertical":
            gradient = f"qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {start_color}, stop:1 {end_color})"
        else:  # horizontal
            gradient = f"qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {start_color}, stop:1 {end_color})"
        
        self._style['background']['background'] = gradient
        return self
    
    # Border methods
    def border(self, width="1px", style="solid", color="#000000"):
        if 'border' not in self._style:
            self._style['border'] = {}
        self._style['border']['border'] = f"{width} {style} {color}"
        return self
    
    def border_radius(self, radius):
        if 'border' not in self._style:
            self._style['border'] = {}
        self._style['border']['border-radius'] = radius
        return self
    
    def border_top(self, width="1px", style="solid", color="#000000"):
        if 'border' not in self._style:
            self._style['border'] = {}
        self._style['border']['border-top'] = f"{width} {style} {color}"
        return self
    
    def border_bottom(self, width="1px", style="solid", color="#000000"):
        if 'border' not in self._style:
            self._style['border'] = {}
        self._style['border']['border-bottom'] = f"{width} {style} {color}"
        return self
    
    # Text/Font methods
    def color(self, color):
        if 'text' not in self._style:
            self._style['text'] = {}
        self._style['text']['color'] = color
        return self
    
    def font_size(self, size):
        if 'text' not in self._style:
            self._style['text'] = {}
        self._style['text']['font-size'] = size
        return self
    
    def font_weight(self, weight):
        if 'text' not in self._style:
            self._style['text'] = {}
        self._style['text']['font-weight'] = weight
        return self
    
    def font_family(self, family):
        if 'text' not in self._style:
            self._style['text'] = {}
        self._style['text']['font-family'] = family
        return self
    
    # Spacing methods
    def padding(self, padding):
        if 'spacing' not in self._style:
            self._style['spacing'] = {}
        self._style['spacing']['padding'] = padding
        return self
    
    def margin(self, margin):
        if 'spacing' not in self._style:
            self._style['spacing'] = {}
        self._style['spacing']['margin'] = margin
        return self
    
    # Size methods
    def width(self, width):
        if 'size' not in self._style:
            self._style['size'] = {}
        self._style['size']['width'] = width
        return self
    
    def height(self, height):
        if 'size' not in self._style:
            self._style['size'] = {}
        self._style['size']['height'] = height
        return self
    
    def min_width(self, width):
        if 'size' not in self._style:
            self._style['size'] = {}
        self._style['size']['min-width'] = width
        return self
    
    def min_height(self, height):
        if 'size' not in self._style:
            self._style['size'] = {}
        self._style['size']['min-height'] = height
        return self
    
    def max_width(self, width):
        if 'size' not in self._style:
            self._style['size'] = {}
        self._style['size']['max-width'] = width
        return self
    
    def max_height(self, height):
        if 'size' not in self._style:
            self._style['size'] = {}
        self._style['size']['max-height'] = height
        return self
    
    # State methods
    def hover_state(self, **kwargs):
        if 'states' not in self._style:
            self._style['states'] = {}
        self._style['states']['hover'] = kwargs
        return self
    
    def pressed_state(self, **kwargs):
        if 'states' not in self._style:
            self._style['states'] = {}
        self._style['states']['pressed'] = kwargs
        return self
    
    def disabled_state(self, **kwargs):
        if 'states' not in self._style:
            self._style['states'] = {}
        self._style['states']['disabled'] = kwargs
        return self
    
    def build(self, selector=""):
        """Build the final Qt stylesheet string"""
        if not selector:
            selector = None
        
        style_parts = []
        
        # Combine all properties
        all_properties = {}
        for category in ['background', 'border', 'text', 'spacing', 'size']:
            if category in self._style:
                all_properties.update(self._style[category])
        
        # Main selector
        if all_properties:
            style_parts.append(self._convert_to_css(selector, all_properties))
        
        # State selectors
        if 'states' in self._style:
            for state, properties in self._style['states'].items():
                state_selector = f"{selector}:{state}"
                style_parts.append(self._convert_to_css(state_selector, properties))
        
        return "\n\n".join(style_parts)

