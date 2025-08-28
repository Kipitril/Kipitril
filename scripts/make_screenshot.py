import argparse
from PIL import Image, ImageDraw, ImageFont


def load_font(preferred_size: int) -> ImageFont.FreeTypeFont:
	# Try a common Unicode-capable font first, fallback to default bitmap font
	for path in (
		"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
		"/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
		"/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
	):
		try:
			return ImageFont.truetype(path, preferred_size)
		except Exception:
			pass
	return ImageFont.load_default()


def wrap_text(text: str, draw: ImageDraw.ImageDraw, font: ImageFont.ImageFont, max_width: int) -> list[str]:
	lines: list[str] = []
	for paragraph in text.split("\n"):
		words = paragraph.split(" ") if paragraph else [""]
		current = ""
		for word in words:
			candidate = word if not current else f"{current} {word}"
			w, _ = draw.textbbox((0, 0), candidate, font=font)[2:]
			if w <= max_width:
				current = candidate
			else:
				if current:
					lines.append(current)
				current = word
		if current:
			lines.append(current)
		# Preserve empty lines
		if paragraph == "":
			lines.append("")
	return lines


def render_image(prompt: str, response: str, output: str, width: int = 1000, padding: int = 24) -> None:
	bg_color = (248, 249, 250)
	text_color = (20, 20, 20)
	header_color = (90, 90, 90)
	border_color = (220, 223, 228)
	box_color = (255, 255, 255)

	font = load_font(18)
	header_font = load_font(20)

	# Temporary canvas for measuring
	img = Image.new("RGB", (width, 10), bg_color)
	draw = ImageDraw.Draw(img)

	content_width = width - padding * 2
	prompt_lines = wrap_text(prompt, draw, font, content_width)
	response_lines = wrap_text(response, draw, font, content_width)

	line_height = font.getbbox("Ag")[3] + 6
	header_height = header_font.getbbox("Ag")[3] + 8
	section_spacing = 18

	# Calculate heights
	inner_padding = 16
	prompt_box_h = inner_padding * 2 + header_height + section_spacing + len(prompt_lines) * line_height
	response_box_h = inner_padding * 2 + header_height + section_spacing + len(response_lines) * line_height
	outer_spacing = 20
	canvas_height = padding + prompt_box_h + outer_spacing + response_box_h + padding

	# Final canvas
	img = Image.new("RGB", (width, canvas_height), bg_color)
	draw = ImageDraw.Draw(img)

	# Draw prompt box
	box_x0 = padding
	box_y0 = padding
	box_x1 = width - padding
	box_y1 = box_y0 + prompt_box_h
	draw.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=10, fill=box_color, outline=border_color)
	draw.text((box_x0 + inner_padding, box_y0 + inner_padding), "Prompt", fill=header_color, font=header_font)

	text_y = box_y0 + inner_padding + header_height + section_spacing
	for line in prompt_lines:
		draw.text((box_x0 + inner_padding, text_y), line, fill=text_color, font=font)
		text_y += line_height

	# Draw response box
	box_y0 = box_y1 + outer_spacing
	box_y1 = box_y0 + response_box_h
	draw.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=10, fill=box_color, outline=border_color)
	draw.text((box_x0 + inner_padding, box_y0 + inner_padding), "AI response", fill=header_color, font=header_font)

	text_y = box_y0 + inner_padding + header_height + section_spacing
	for line in response_lines:
		draw.text((box_x0 + inner_padding, text_y), line, fill=text_color, font=font)
		text_y += line_height

	img.save(output)


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("--prompt", required=True)
	parser.add_argument("--response", required=True)
	parser.add_argument("--output", default="/workspace/screenshot_prompt_response.png")
	args = parser.parse_args()
	render_image(args.prompt, args.response, args.output)
	print(args.output)


if __name__ == "__main__":
	main()

