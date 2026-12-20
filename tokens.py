from tokenizers import Tokenizer
from jinja2.sandbox import ImmutableSandboxedEnvironment
from pathlib import Path
p=Path('compact/hf/tokenizer-compat')
tok=Tokenizer.from_file(str(p/'tokenizer.json'))
def fail(e):
    raise ValueError(e)
import re
template=ImmutableSandboxedEnvironment(trim_blocks=True,lstrip_blocks=True,extensions=['jinja2.ext.loopcontrols']).from_string(re.sub(r'{%-?\s*(?:end)?generation\s*-?%}', '',(p/'chat_template.jinja').read_text()))
for i,q in enumerate(['Сколько будет 100-7? Ответь только числом.', 'Назови столицу Франции одним словом.', 'Объясни программисту на русском языке, как работает кеширование префиксов в языковых моделях. Напиши подробную статью с тремя примерами и разбором ограничений.', 'Перечисли по порядку целые числа от 1 до 200 через запятую.']):
    text=template.render(raise_exception=fail,messages=[dict(role='user',content=q)],reasoning_effort='off',enable_thinking=False,add_generation_prompt=True,tokenize=False)
    ids=tok.encode(text,add_special_tokens=False).ids
    print(len(ids),ids[:4],repr(text))
    Path(f'test{i}.tokens').write_text(','.join(map(str,ids))+'\n')
