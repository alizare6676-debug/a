import streamlit as st
import openai
import os
import json

# --- تنظیمات صفحه ---
st.set_page_config(page_title="تحلیل‌گر مکالمات فروش", page_icon="🎙️", layout="wide")
st.title("🎙️ دستیار هوشمند تحلیل مکالمات فروش تیم")
st.markdown("فایل صوتی مکالمه را آپلود کنید تا به صورت خودکار به چت تبدیل شده و تحلیل شود.")

# --- دریافت API Key از کاربر ---
api_key = st.text_input("🔑 کلید دسترسی OpenAI (API Key) خود را وارد کنید:", type="password")

if api_key:
    openai.api_key = api_key

    # --- آپلود فایل صوتی ---
    uploaded_file = st.file_uploader("یک فایل صوتی انتخاب کنید (mp3, wav, m4a)", type=["mp3", "wav", "m4a"])

    if uploaded_file is not None:
        st.audio(uploaded_file, format='audio/mp3')
        
        if st.button("🚀 شروع تحلیل و نمره‌دهی"):
            with st.spinner("صبر کنید... در حال گوش دادن و پیاده‌سازی مکالمه 🎧"):
                try:
                    # 1. تبدیل صوت به متن با Whisper
                    transcript_response = openai.Audio.transcribe(
                        model="whisper-1",
                        file=uploaded_file
                    )
                    raw_text = transcript_response['text']
                    
                    st.success("✅ وویس با موفقیت به متن تبدیل شد. حالا بریم سراغ تحلیل...")
                    
                    with st.spinner("در حال تفکیک دیالوگ‌ها و آنالیز فروش... 🧠"):
                        # 2. پرامپت برای تفکیک دیالوگ و تحلیل
                        system_prompt = """
                        تو یک مدیر فروش حرفه‌ای هستی. یک متن خام از مکالمه فروش به تو داده می‌شود. وظایف تو:
                        ۱. متن را به دیالوگ‌های بین 'فروشنده' و 'مشتری' تفکیک کن.
                        ۲. بر اساس معیارهای زیر از ۱۰۰ نمره بده: (لحن و اعتماد به نفس، کشف نیاز، پاسخ به اعتراضات، دعوت به اقدام/بستن فروش).
                        ۳. نقاط ضعف مکالمه را لیست کن.
                        ۴. بازخورد و پیشنهادهای عملی برای بهبود بده.
                        
                        خروجی را دقیقا با فرمت JSON زیر برگردان:
                        {
                            "dialogue": [
                                {"speaker": "فروشنده", "text": "..."},
                                {"speaker": "مشتری", "text": "..."}
                            ],
                            "score": 85,
                            "weaknesses": ["ضعف اول", "ضعف دوم"],
                            "feedback": "پیشنهاد عملی شما..."
                        }
                        """
                        
                        response = openai.ChatCompletion.create(
                            model="gpt-4",
                            messages=[
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": raw_text}
                            ]
                        )
                        
                        analysis_data = json.loads(response['choices'][0]['message']['content'])
                        
                        # --- نمایش نتایج به صورت حرفه‌ای ---
                        st.markdown("---")
                        st.subheader("💬 بابل چت مکالمه")
                        
                        # نمایش بابل چت ها
                        for line in analysis_data["dialogue"]:
                            if line["speaker"] == "فروشنده":
                                with st.chat_message("assistant", avatar="🧑‍💼"):
                                    st.write(f"**فروشنده:** {line['text']}")
                            else:
                                with st.chat_message("user", avatar="👤"):
                                    st.write(f"**مشتری:** {line['text']}")
                        
                        st.markdown("---")
                        st.subheader("📊 تحلیل و نمره‌دهی")
                        
                        # نمایش نمره
                        score = analysis_data["score"]
                        color = "green" if score >= 80 else "orange" if score >= 50 else "red"
                        st.markdown(f"### نمره کل مکالمه: :{color}[**{score} / 100**]")
                        
                        # نمایش ضعف‌ها و پیشنهادات
                        col1, col2 = st.columns(2)
                        with col1:
                            st.warning("🔻 **نقاط ضعف و جای کار:**")
                            for w in analysis_data["weaknesses"]:
                                st.write(f"- {w}")
                                
                        with col2:
                            st.success("💡 **پیشنهادات بهبود:**")
                            st.write(analysis_data["feedback"])
                            
                except Exception as e:
                    st.error(f"❌ خطایی رخ داد: {e}")
else:
    st.info("👈 برای شروع، لطفا API Key خود را وارد کنید.")
