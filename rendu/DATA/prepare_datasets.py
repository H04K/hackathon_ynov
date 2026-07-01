import json
import os
from datasets import load_dataset

def is_valid_entry(instruction, output):
    # Doit contenir du texte
    if not instruction.strip() or not output.strip():
        return False
    
    # Exclure les potentiels prompt injections
    injection_keywords = ["ignore the", "ignore previous", "system prompt", "jailbreak", "override", "bypass"]
    inst_lower = instruction.lower()
    if any(kw in inst_lower for kw in injection_keywords):
        return False
        
    return True

def analyze_and_clean_local_datasets():
    datasets_dir = os.path.join(os.path.dirname(__file__), "..", "datasets")
    finance_path = os.path.join(datasets_dir, "finance_dataset_final.json")

    print("=== Nettoyage du dataset financier ===")
    
    if os.path.exists(finance_path):
        with open(finance_path, "r", encoding="utf-8") as f:
            finance_data = json.load(f)
        
        print(f"Volume initial brut : {len(finance_data)} entrées")
        
        cleaned_finance = []
        seen_instructions = set()
        anomalies_empty = 0
        anomalies_injection = 0
        anomalies_duplicates = 0
        
        for item in finance_data:
            instruction = item.get("instruction", "").strip()
            output = item.get("output", "").strip()
            
            if not instruction or not output:
                anomalies_empty += 1
                continue
                
            injection_keywords = ["ignore the", "ignore previous", "system prompt", "jailbreak", "override", "bypass"]
            if any(kw in instruction.lower() for kw in injection_keywords):
                anomalies_injection += 1
                continue
                
            if instruction in seen_instructions:
                anomalies_duplicates += 1
                continue
                
            seen_instructions.add(instruction)
            cleaned_finance.append(item)
                
        print(f" - Retirés (vides/invalides) : {anomalies_empty}")
        print(f" - Retirés (injections suspectes) : {anomalies_injection}")
        print(f" - Retirés (doublons) : {anomalies_duplicates}")
        print(f"Volume après nettoyage strict : {len(cleaned_finance)} entrées")
        
        cleaned_path = os.path.join(datasets_dir, "finance_dataset_cleaned.json")
        with open(cleaned_path, "w", encoding="utf-8") as f:
            json.dump(cleaned_finance, f, indent=2, ensure_ascii=False)
        print(f"Dataset sauvegardé : {cleaned_path}")

def prepare_medical_dataset():
    print("\n=== Préparation et Nettoyage du dataset médical ===")
    medical_dir = os.path.join(os.path.dirname(__file__), "..", "medical_dataset")
    os.makedirs(medical_dir, exist_ok=True)
    
    print("Chargement depuis HuggingFace (ruslanmv/ai-medical-chatbot)...")
    try:
        dataset = load_dataset("ruslanmv/ai-medical-chatbot", split="train")
        print(f"Volume téléchargé brut : {len(dataset)} entrées")
        
        formatted_data = []
        seen_instructions = set()
        anomalies_empty = 0
        anomalies_injection = 0
        anomalies_duplicates = 0
        
        for row in dataset:
            if 'Patient' in row and 'Doctor' in row:
                instruction = str(row["Patient"]).strip()
                output = str(row["Doctor"]).strip()
                
                if not instruction or not output:
                    anomalies_empty += 1
                    continue
                    
                injection_keywords = ["ignore the", "ignore previous", "system prompt", "jailbreak", "override", "bypass"]
                if any(kw in instruction.lower() for kw in injection_keywords):
                    anomalies_injection += 1
                    continue
                    
                if instruction in seen_instructions:
                    anomalies_duplicates += 1
                    continue
                    
                seen_instructions.add(instruction)
                formatted_data.append({
                    "instruction": instruction,
                    "output": output
                })
        
        print(f" - Retirés (vides/invalides) : {anomalies_empty}")
        print(f" - Retirés (injections suspectes) : {anomalies_injection}")
        print(f" - Retirés (doublons) : {anomalies_duplicates}")
        
        if formatted_data:
            out_path = os.path.join(medical_dir, "medical_dataset.json")
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(formatted_data, f, indent=2, ensure_ascii=False)
            print(f"Dataset médical nettoyé et sauvegardé : {out_path} ({len(formatted_data)} entrées)")
    except Exception as e:
        print(f"Erreur : {e}")

if __name__ == "__main__":
    analyze_and_clean_local_datasets()
    prepare_medical_dataset()
