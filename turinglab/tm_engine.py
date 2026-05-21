# turinglab/tm_engine.py
import yaml
from dataclasses import dataclass
from typing import List, Dict, Set, Any

@dataclass
class TapeConfiguration:
    """Her adımda şeridin anlık durumunu kaydeden veri sınıfı."""
    state: str
    tape: str
    head_position: int

@dataclass
class RunResult:
    """Turing Makinesi çalışması bittiğinde döndürülen sonuç nesnesi."""
    accepted: bool
    reason: str  # "accept", "no_transition", "timeout"
    final_tape: str
    steps: int
    history: List[TapeConfiguration]

class Tape:
    """Turing Makinesinin sonsuz şerit mekanizmasını simüle eden sınıf."""
    def __init__(self, initial_string: str, blank_symbol: str = "B"):
        self.blank_symbol = blank_symbol
        # Şeridi mutable (değiştirilebilir) bir liste olarak tutuyoruz (Sıkça yapılan hata uyarısı için)
        self.tape_list = list(initial_string) if initial_string else [blank_symbol]
        
    def read(self, position: int) -> str:
        """Belirtilen indeksteki sembolü okur. İndeks dışı alanlar blank semboldür."""
        if position < 0:
            return self.blank_symbol
        if position >= len(self.tape_list):
            return self.blank_symbol
        return self.tape_list[position]

    def write(self, position: int, symbol: str):
        """Belirtilen indekse sembol yazar, gerekirse şeridi sağa doğru genişletir."""
        if position < 0:
            return
        while position >= len(self.tape_list):
            self.tape_list.append(self.blank_symbol)
        self.tape_list[position] = symbol

    def get_string(self) -> str:
        """Şeridin anlık string halini üretir."""
        return "".join(self.tape_list)


class SingleTapeTM:
    """Deterministic Single-Tape Turing Machine Motoru."""
    def __init__(self, config: Dict[str, Any]):
        self.name: str = config.get("name", "Unnamed_TM")
        self.states: Set[str] = set(config.get("states", []))
        self.input_alphabet: Set[str] = set(config.get("input_alphabet", []))
        self.tape_alphabet: Set[str] = set(config.get("tape_alphabet", []))
        self.blank: str = config.get("blank", "B")
        self.start_state: str = config.get("start_state", "")
        self.accept_states: Set[str] = set(config.get("accept_states", []))
        self.reject_states: Set[str] = set(config.get("reject_states", []))
        
        self.transitions: Dict[tuple, dict] = {}
        self._parse_transitions(config.get("transitions", []))

    def _parse_transitions(self, transition_list: List[Dict[str, Any]]):
        for t in transition_list:
            state = t.get("state")
            read = t.get("read")
            self.transitions[(state, read)] = {
                "next": t.get("next"),
                "write": t.get("write"),
                "move": t.get("move")
            }

    @classmethod
    def from_yaml(cls, filepath: str) -> "SingleTapeTM":
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            if not data or not isinstance(data, dict):
                raise ValueError("YAML formatı geçersiz veya boş.")
            return cls(data)
        except Exception as e:
            raise ValueError(f"YAML Okuma Hatası: {str(e)}")

    def run(self, input_string: str, max_steps: int = 1000, verbose: bool = False) -> RunResult:
        """Girdi dizgisini verilen maksimum adım sınırı ile TM üzerinde çalıştırır."""
        tape = Tape(input_string, self.blank)
        current_state = self.start_state
        head_position = 0
        steps = 0
        history: List[TapeConfiguration] = []

        history.append(TapeConfiguration(
            state=current_state,
            tape=tape.get_string(),
            head_position=head_position
        ))

        while steps < max_steps:
            # Kabul veya ret durumuna adimin en basinda ulasildi mi kontrol et
            if current_state in self.accept_states:
                if verbose:
                    print(f"Adım {steps} | Durum: {current_state} | Şerit: {self._format_verbose(tape, head_position)} | KABUL")
                return RunResult(True, "accept", tape.get_string().strip(self.blank), steps, history)
            
            if current_state in self.reject_states:
                return RunResult(False, "reject", tape.get_string().strip(self.blank), steps, history)

            current_char = tape.read(head_position)
            key = (current_state, current_char)

            if key not in self.transitions:
                return RunResult(False, "no_transition", tape.get_string().strip(self.blank), steps, history)

            transition = self.transitions[key]
            
            if verbose:
                print(f"Adım {steps} | Durum: {current_state} | Şerit: {self._format_verbose(tape, head_position)} | Hareket: {transition['move']}")

            tape.write(head_position, transition["write"])
            
            current_state = transition["next"]
            move = transition["move"]

            if move == "R":
                head_position += 1
            elif move == "L":
                head_position -= 1
                if head_position < 0:
                    head_position = 0 

            steps += 1

            history.append(TapeConfiguration(
                state=current_state,
                tape=tape.get_string(),
                head_position=head_position
            ))

        return RunResult(False, "timeout", tape.get_string().strip(self.blank), steps, history)

    def _format_verbose(self, tape: Tape, head_pos: int) -> str:
        tape_str = tape.get_string()
        if head_pos < len(tape_str):
            return tape_str[:head_pos] + f"[{tape_str[head_pos]}]" + tape_str[head_pos+1:]
        else:
            return tape_str + f"[{self.blank}]"