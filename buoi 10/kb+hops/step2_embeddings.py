import os
import sys
import gc
import time
import json
import pickle
import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModel
from typing import List, Dict, Any

# Ensure UTF-8 output encoding for Windows console
sys.stdout.reconfigure(encoding='utf-8')

# Import Step 1 chunking module
from step1_chunking import process_all_documents

def mean_pooling(model_output, attention_mask):
    """
    Performs mean pooling on token embeddings weighted by attention mask.
    """
    token_embeddings = model_output[0]  # First element contains token embeddings
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    sum_embeddings = torch.sum(token_embeddings * input_mask_expanded, 1)
    sum_mask = torch.clamp(input_mask_expanded.sum(1), min=1e-9)
    return sum_embeddings / sum_mask

def generate_embeddings_step2():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_name = "thuannc/vi-distilled-msmarco-MiniLM-L12-cos-v5"
    device = "cpu"
    
    # Optimize CPU threads
    num_threads = min(os.cpu_count() or 4, 8)
    torch.set_num_threads(num_threads)
    gc.collect()
    
    print("\n" + "=" * 90)
    print(" BƯỚC 2: TẠO VECTOR NHÚNG (EMBEDDINGS) VỚI PYTORCH CPU")
    print("=" * 90)
    print(f" • Phiên bản PyTorch: {torch.__version__}")
    print(f" • Số CPU threads được sử dụng: {num_threads} / {os.cpu_count()} cores")
    print(f" • Thiết bị phần cứng được chọn: {device.upper()} (Sử dụng PyTorch CPU theo yêu cầu)")
    print(f" • Mô hình nhúng tiếng Việt: '{model_name}'")
    
    # 1. Load HuggingFace Tokenizer & Model
    print(f"\n ⏳ Đang nạp mô hình nhúng tiếng Việt: '{model_name}'...")
    start_load = time.time()
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name).to(device)
    model.eval()
    load_time = time.time() - start_load
    print(f" ✅ Nạp mô hình thành công trong {load_time:.2f} giây!")
    
    # 2. Run Step 1 chunking or load chunks.json
    chunks_json_path = os.path.join(base_dir, "chunks.json")
    rel_json_path = os.path.join(base_dir, "relationships.json")
    
    if not os.path.exists(chunks_json_path) or not os.path.exists(rel_json_path):
        print("\n ⏳ Đang tiến hành làm sạch HTML và phân tách văn bản từ Bước 1...")
        process_all_documents()
        
    with open(chunks_json_path, "r", encoding="utf-8") as f:
        all_chunks = json.load(f)
        
    with open(rel_json_path, "r", encoding="utf-8") as f:
        all_relationships = json.load(f)
        
    print(f"\n 🚀 Bắt đầu nhúng véc-tơ cho {len(all_chunks)} chunks...")
    
    # 3. Extract text content to embed
    texts_to_embed = [f"{c.get('header', '')}\n{c.get('content', '')}".strip() for c in all_chunks]
    
    # 4. Generate embeddings in batches
    batch_size = 8
    embeddings_list = []
    start_embed = time.time()
    
    with torch.no_grad():
        for i in range(0, len(texts_to_embed), batch_size):
            batch_texts = texts_to_embed[i : i + batch_size]
            encoded_inputs = tokenizer(
                batch_texts,
                padding=True,
                truncation=True,
                max_length=256,
                return_tensors="pt"
            ).to(device)
            
            model_output = model(**encoded_inputs)
            pooled_embeddings = mean_pooling(model_output, encoded_inputs["attention_mask"])
            normalized_embeddings = F.normalize(pooled_embeddings, p=2, dim=1)
            
            embeddings_list.append(normalized_embeddings.cpu().numpy())
            
            completed = min(i + batch_size, len(texts_to_embed))
            elapsed = time.time() - start_embed
            speed = completed / elapsed if elapsed > 0 else 0
            print(f"  • Tiến độ nhúng: {completed}/{len(texts_to_embed)} chunks ({completed/len(texts_to_embed)*100:.1f}%) | Tốc độ: {speed:.2f} chunks/giây...")

    embeddings = np.vstack(embeddings_list)
    embed_time = time.time() - start_embed
    embedding_dim = embeddings.shape[1]
    
    print(f"\n ✅ Đã nhúng thành công {len(all_chunks)} chunks!")
    print(f"  • Thời gian nhúng: {embed_time:.2f} giây ({len(all_chunks)/embed_time:.2f} chunks/giây)")
    print(f"  • Kích thước Véc-tơ (Embedding Dimension): {embedding_dim} chiều")
    print(f"  • Kiểu dữ liệu véc-tơ: {embeddings.dtype}")
    
    # 5. Attach embedding vectors to chunk dicts
    for idx, c in enumerate(all_chunks):
        c["embedding"] = embeddings[idx].tolist()
        
    # 6. Save embedded dataset to PKL & JSON
    pkl_path = os.path.join(base_dir, "chunks_with_embeddings.pkl")
    json_embed_path = os.path.join(base_dir, "chunks_with_embeddings.json")
    
    save_data = {
        "model_name": model_name,
        "embedding_dim": embedding_dim,
        "chunks": all_chunks,
        "relationships": all_relationships,
        "embeddings": embeddings
    }
    
    with open(pkl_path, "wb") as f:
        pickle.dump(save_data, f)
        
    with open(json_embed_path, "w", encoding="utf-8") as f:
        json.dump({
            "model_name": model_name,
            "embedding_dim": embedding_dim,
            "total_chunks": len(all_chunks),
            "chunks": all_chunks,
            "relationships": all_relationships
        }, f, ensure_ascii=False, indent=2)
        
    print(f"\n 💾 Đã lưu thành công dữ liệu chunks kèm vector nhúng vào tệp: '{os.path.basename(pkl_path)}'")
    
    # 7. Print Sample Demonstration Report
    print("\n" + "=" * 90)
    print(" DEMO KẾT QUẢ TẠO VECTOR NHÚNG (EMBEDDING SAMPLE REPORT)")
    print("=" * 90)
    
    sample_indices = [0, 4, 9] if len(all_chunks) >= 10 else list(range(min(3, len(all_chunks))))
    for sample_idx in sample_indices:
        c = all_chunks[sample_idx]
        vec = np.array(c["embedding"])
        norm = np.linalg.norm(vec)
        
        print(f"\n 📌 [Chunk #{sample_idx+1}] ID: {c['chunk_id']} | Type: {c['chunk_type']}")
        print(f"  • Document ID: {c['doc_id']}")
        print(f"  • Header: {c.get('header', 'N/A')}")
        print(f"  • Text Snippet (70 chars): {c['content'][:70].replace(chr(10), ' ')}...")
        print(f"  • Vector Dimension: {len(vec)} chiều")
        print(f"  • Vector L2 Norm: {norm:.4f} (Đã chuẩn hóa cosine)")
        print(f"  • 5 Giá trị đầu tiên của véc-tơ: [{vec[0]:.6f}, {vec[1]:.6f}, {vec[2]:.6f}, {vec[3]:.6f}, {vec[4]:.6f}, ...]")
        
    print("\n" + "=" * 90)
    print(" TỔNG KẾT BƯỚC 2: TẠO EMBEDDING BẰNG THUANNC/VI-DISTILLED-MSMARCO-MINILM-L12-COS-V5 TRÊN CPU")
    print(f"  • Số lượng Chunks đã nhúng véc-tơ: {len(all_chunks)}")
    print(f"  • Chiều véc-tơ: {embedding_dim} chiều")
    print(f"  • Môi trường thực thi: PyTorch CPU ({device.upper()})")
    print(f"  • Tệp sẵn sàng lưu trữ/truy vấn: '{os.path.basename(pkl_path)}'")
    print("=" * 90 + "\n")

if __name__ == "__main__":
    generate_embeddings_step2()
