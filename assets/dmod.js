/*
 * dmod in a browser - the page as dmodOS shows it, without dmodOS. On the device dmod.prop / get / set / onchange / emit are the properties and
 * the events of the view (what the application sets and is told); the conversion does not run this file. Here the page can be designed in a
 * browser: dmod.set() plays the part of the application (it changes a property and the page reacts), dmod.emit() shows what the page tells it.
 */
(function () {
    const props = {};
    const listeners = {};
    window.dmod = {
        prop(name, initial) { if (!(name in props)) props[name] = initial; return props[name]; },
        get(name) { return props[name]; },
        set(name, value) {
            if (props[name] === value) return;
            props[name] = value;
            (listeners[name] || []).forEach(fn => fn());
        },
        onchange(name, fn) { (listeners[name] = listeners[name] || []).push(fn); },
        emit(name, value) { console.log('emit', name, value); },
    };
})();
