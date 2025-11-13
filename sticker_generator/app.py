from flask import Flask, render_template, request, send_file, jsonify
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from io import BytesIO
import base64
import os
import math

app = Flask(__name__)

def hex_to_rgb(hex_color):
    """Convert hex color to RGB tuple"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def create_gradient(width, height, color1, color2, direction='horizontal'):
    """Create a gradient image"""
    base = Image.new('RGB', (width, height), color1)
    top = Image.new('RGB', (width, height), color2)
    mask = Image.new('L', (width, height))
    mask_data = []
    
    for y in range(height):
        for x in range(width):
            if direction == 'horizontal':
                mask_data.append(int(255 * (x / width)))
            elif direction == 'vertical':
                mask_data.append(int(255 * (y / height)))
            elif direction == 'diagonal':
                mask_data.append(int(255 * ((x + y) / (width + height))))
            else:  # radial
                center_x, center_y = width / 2, height / 2
                distance = math.sqrt((x - center_x)**2 + (y - center_y)**2)
                max_distance = math.sqrt(center_x**2 + center_y**2)
                mask_data.append(int(255 * (distance / max_distance)))
    
    mask.putdata(mask_data)
    base.paste(top, (0, 0), mask)
    return base

def get_font(size):
    """Get font with fallback options"""
    font_paths = [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',
        '/System/Library/Fonts/Helvetica.ttc',
        'C:\\Windows\\Fonts\\arial.ttf',
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size)
            except:
                pass
    
    return ImageFont.load_default()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_sticker():
    try:
        data = request.json
        
        # Get parameters
        text = data.get('text', 'Cool Sticker')
        width = int(data.get('width', 400))
        height = int(data.get('height', 400))
        bg_color = data.get('bgColor', '#FF6B6B')
        text_color = data.get('textColor', '#FFFFFF')
        font_size = int(data.get('fontSize', 48))
        shape = data.get('shape', 'rounded')
        border_width = int(data.get('borderWidth', 0))
        border_color = data.get('borderColor', '#000000')
        use_gradient = data.get('useGradient', False)
        gradient_color = data.get('gradientColor', '#4ECDC4')
        gradient_direction = data.get('gradientDirection', 'horizontal')
        shadow = data.get('shadow', False)
        
        # Create base image
        if use_gradient:
            img = create_gradient(width, height, 
                                hex_to_rgb(bg_color), 
                                hex_to_rgb(gradient_color),
                                gradient_direction)
        else:
            img = Image.new('RGB', (width, height), hex_to_rgb(bg_color))
        
        # Apply shape mask
        mask = Image.new('L', (width, height), 0)
        mask_draw = ImageDraw.Draw(mask)
        
        if shape == 'circle':
            mask_draw.ellipse([0, 0, width, height], fill=255)
        elif shape == 'rounded':
            radius = min(width, height) // 8
            mask_draw.rounded_rectangle([0, 0, width, height], radius=radius, fill=255)
        else:  # rectangle
            mask_draw.rectangle([0, 0, width, height], fill=255)
        
        # Apply mask
        output = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        img_rgba = img.convert('RGBA')
        output.paste(img_rgba, (0, 0), mask)
        
        # Add shadow if enabled
        if shadow:
            shadow_img = Image.new('RGBA', (width + 20, height + 20), (0, 0, 0, 0))
            shadow_mask = Image.new('L', (width, height), 0)
            shadow_draw = ImageDraw.Draw(shadow_mask)
            
            if shape == 'circle':
                shadow_draw.ellipse([0, 0, width, height], fill=128)
            elif shape == 'rounded':
                radius = min(width, height) // 8
                shadow_draw.rounded_rectangle([0, 0, width, height], radius=radius, fill=128)
            else:
                shadow_draw.rectangle([0, 0, width, height], fill=128)
            
            shadow_mask = shadow_mask.filter(ImageFilter.GaussianBlur(10))
            shadow_base = Image.new('RGBA', (width, height), (0, 0, 0, 100))
            shadow_img.paste(shadow_base, (10, 10), shadow_mask)
            shadow_img.paste(output, (0, 0), output)
            output = shadow_img
            width += 20
            height += 20
        
        # Add border
        if border_width > 0:
            draw = ImageDraw.Draw(output)
            border_rgb = hex_to_rgb(border_color)
            offset = 10 if shadow else 0
            
            for i in range(border_width):
                if shape == 'circle':
                    draw.ellipse([offset + i, offset + i, 
                                 width - offset - i - 1, height - offset - i - 1], 
                                outline=border_rgb)
                elif shape == 'rounded':
                    radius = min(width - offset * 2, height - offset * 2) // 8
                    draw.rounded_rectangle([offset + i, offset + i, 
                                          width - offset - i - 1, height - offset - i - 1],
                                         radius=radius, outline=border_rgb)
                else:
                    draw.rectangle([offset + i, offset + i, 
                                  width - offset - i - 1, height - offset - i - 1],
                                 outline=border_rgb)
        
        # Add text
        draw = ImageDraw.Draw(output)
        font = get_font(font_size)
        
        # Split text into lines
        lines = text.split('\n')
        
        # Calculate total text height
        line_heights = []
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_heights.append(bbox[3] - bbox[1])
        
        total_height = sum(line_heights) + (len(lines) - 1) * 10
        
        # Draw each line centered
        y_offset = (height - total_height) // 2
        offset = 10 if shadow else 0
        
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            y = y_offset + sum(line_heights[:i]) + i * 10
            
            # Add text shadow for better readability
            draw.text((x + 2, y + 2), line, font=font, fill=(0, 0, 0, 128))
            draw.text((x, y), line, font=font, fill=hex_to_rgb(text_color))
        
        # Convert to base64
        buffer = BytesIO()
        output.save(buffer, format='PNG')
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return jsonify({
            'success': True,
            'image': f'data:image/png;base64,{img_base64}'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/download', methods=['POST'])
def download_sticker():
    try:
        data = request.json
        image_data = data.get('image', '')
        
        # Remove data URL prefix
        image_data = image_data.split(',')[1]
        image_bytes = base64.b64decode(image_data)
        
        buffer = BytesIO(image_bytes)
        buffer.seek(0)
        
        return send_file(buffer, mimetype='image/png', 
                        as_attachment=True, 
                        download_name='cool_sticker.png')
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
