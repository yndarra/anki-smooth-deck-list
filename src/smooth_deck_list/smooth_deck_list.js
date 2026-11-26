// Smooth Deck List — выделение (Shift+клик) и раскрытие (+/−) колод без перерисовки страницы.
// Python размечает строки: data-sdb-p — родитель, data-sdb-c — "1" свёрнута / "0" раскрыта / "" нет подколод;
// подколоды свёрнутых колод уже есть в таблице, но скрыты классом sdb-hidden.
(function () {
    "use strict";
    if (window.__sdbInstalled) return; // страница перерисовалась целиком — скрипт новый
    window.__sdbInstalled = true;

    function rowOf(el) {
        return el && el.closest ? el.closest("tr.deck") : null;
    }

    // Показать/спрятать подколоды колоды id. Раскрытые подколоды открывают своих детей,
    // свёрнутые — нет; при сворачивании прячется всё поддерево.
    function setChildrenVisible(id, show) {
        document.querySelectorAll("tr.deck[data-sdb-p='" + id + "']").forEach(function (tr) {
            tr.classList.toggle("sdb-hidden", !show);
            setChildrenVisible(tr.id, show && tr.dataset.sdbC === "0");
        });
    }

    function toggle(row, anchor) {
        const collapsed = row.dataset.sdbC !== "1"; // новое состояние
        row.dataset.sdbC = collapsed ? "1" : "0";
        anchor.textContent = collapsed ? "+" : "-";
        setChildrenVisible(row.id, !collapsed);
        pycmd("sdb_collapse:" + row.id + ":" + (collapsed ? "1" : "0"));
    }

    function select(row) {
        if (row.classList.contains("current")) return;
        document.querySelectorAll("tr.deck.current").forEach(function (tr) {
            tr.classList.remove("current");
        });
        row.classList.add("current");
        pycmd("sdb_select:" + row.id);
    }

    function isControl(el) {
        // Значок свёртки и шестерёнка работают как обычно, даже с Shift.
        return !!(el.closest && el.closest("a.collapse, td.opts"));
    }

    // Shift + нажатие кнопки мыши: выделяем сразу на mousedown (не ждём click,
    // который теряется, если мышь чуть сдвинулась) и не даём выделиться тексту.
    document.addEventListener("mousedown", function (e) {
        if (e.button !== 0 || !e.shiftKey || isControl(e.target)) return;
        const row = rowOf(e.target);
        if (!row) return;
        e.preventDefault();
        select(row);
    }, true);

    document.addEventListener("click", function (e) {
        const row = rowOf(e.target);
        if (!row) return;
        const anchor = e.target.closest("a.collapse");
        if (anchor && (row.dataset.sdbC === "0" || row.dataset.sdbC === "1")) {
            // Свёртка на месте вместо pycmd("collapse:…") с перерисовкой всего списка.
            e.preventDefault();
            e.stopPropagation();
            toggle(row, anchor);
            return;
        }
        if (e.shiftKey && !isControl(e.target)) {
            // Уже выделено на mousedown; гасим Anki-обработчики строки и ссылки
            // (Shift+клик по названию иначе открывал бы колоду).
            e.preventDefault();
            e.stopPropagation();
        }
    }, true);
})();
