import os
import shutil
import base64
from openai import OpenAI

client = OpenAI()

def encode_image_to_base64(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def main():
    NUM_SUBPAGES = 10
    raw_folder = "subpages"
    refined_folder = "subpages_refined"
    os.makedirs(refined_folder, exist_ok=True)

    for i in range(20, NUM_SUBPAGES + 20):
        subpage_dir = os.path.join(raw_folder, f"subpage_{i}")
        text_path = os.path.join(subpage_dir, "text.txt")
        image_path = os.path.join(subpage_dir, "image.jpg")

        if not (os.path.isfile(text_path) and os.path.isfile(image_path)):
            print(f"Skipping subpage_{i}: missing 'text.txt' or 'image.jpg'.")
            continue

        with open(text_path, "r", encoding="utf-8") as f:
            subpage_text = f.read()

        # Base64 the local image
        base64_image = encode_image_to_base64(image_path)
        image_data_url = f"data:image/jpeg;base64,{base64_image}"

        # Build messages
        messages = [
            {
                "role": "developer",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are helping to create training data for a universal stock "
                            "chart analysis teacher model.\n\n"
                            "Please return an output in this exact format:\n\n"
                            'name of the file: "Some Pattern Name"\n\n'
                            'Expected output: "Explanation of the picture educational text"\n\n'
                            "Write the 'Expected output' in the style of a teacher standing at "
                            "a whiteboard, referencing the chart visually. For instance, say "
                            "\"In this chart, we can see...\" or \"Observe in the chart that...\". "
                            "The goal is a warm, instructional tone that guides a student through "
                            "the chart's details but still detailed and educational.\n\n"
                            "Refine the text from the subpage into a helpful, general explanation. "
                            "The subpage text is only reference material.\n"
                            "The explanation should mention the pattern's name, key characteristics, and typical market behavior."
                        )
                    }
                ]
            },

            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Here is the local chart image + raw text."},
                    {"type": "image_url", "image_url": {"url": image_data_url}},
                    {"type": "text", "text": subpage_text},
                ]
            }
        ]

        try:
            completion = client.chat.completions.create(
                model="gpt-4o-mini",  # or "gpt-4o-mini"
                messages=messages,
            )
        except Exception as e:
            print(f"Error calling API for subpage_{i}: {e}")
            continue

        # The text is in completion.choices[0].message.content
        gpt_message_obj = completion.choices[0].message
        gpt_text = gpt_message_obj.content  # This is the entire string reply

        print("RAW MESSAGE OBJECT:")
        print(gpt_message_obj)
        print("---")

        print(f"\n=== GPT Response (Raw) for subpage_{i} ===\n{gpt_text}\n")

        # Now parse out "name of the file:" and "Expected output:"
        pattern_name = "Unknown"
        explanation_text = []
        lines = gpt_text.split("\n")
        current_section = None

        for line in lines:
            raw_line = line.strip()
            lower_line = raw_line.lower()

            if lower_line.startswith("name of the file:"):
                # parse pattern name from the line
                name_part = raw_line.split(":", 1)[1].strip()
                pattern_name = name_part.strip('"').strip()
                current_section = None

            elif lower_line.startswith("expected output:"):
                # parse the remainder of the same line first
                remainder = raw_line.split(":", 1)[1].strip()
                # if remainder is quoted, remove quotes
                if remainder.startswith('"') and remainder.endswith('"'):
                    remainder = remainder.strip('"')
                # append to explanation
                if remainder:
                    explanation_text.append(remainder)

                # now set current_section in case more lines follow
                current_section = "explanation"

            else:
                # If we are in explanation mode, gather lines
                if current_section == "explanation":
                    explanation_text.append(raw_line)

        explanation_str = "\n".join(explanation_text).strip()
        if not explanation_str:
            explanation_str = "(No explanation found)"

        # Create subfolder named after the pattern
        sanitized_name = "".join(
            c if c.isalnum() or c in " .-_()" else "_"
            for c in pattern_name
        ).strip()
        if not sanitized_name:
            sanitized_name = f"subpage_{i}"

        out_dir = os.path.join(refined_folder, sanitized_name)
        os.makedirs(out_dir, exist_ok=True)

        # Copy the image to the refined folder
        chart_path = os.path.join(out_dir, "chart.jpg")
        shutil.copy2(image_path, chart_path)

        # Write the explanation to a file
        explanation_path = os.path.join(out_dir, "explanation")
        with open(explanation_path, "w", encoding="utf-8") as f:
            f.write(explanation_str)

        print(f"Created refined subpage at: {out_dir}\n")

if __name__ == "__main__":
    main()
