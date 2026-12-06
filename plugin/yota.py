# -*- coding: utf8 -*-
''' Автор ArtyLa '''
import browsercontroller, store, logging

icon = '789C9593CB2B44511CC7BF1E49918429C98285A2C9D6C64E91CD142B0B0BB3B555FC0962E71FC0828D479E83A99944C32499143316081393CC9DFB987BE7DE3BF7EDB81E79D4BDD7AF3E9BF3EB7BCEF77C7FE7F404BACA615717A19D50FB41095ADE1B1FFDEF6559D67FF95DF6BAF2B209434EC3327528540C1A7F65AFAB4C0C3A7FEEA857A52CE82D1FE4D40498CB29306B656036AAA07209E4F63A209C041CF59A4C830DF9205D8C221B1B06BB061B29BD0866B70585D34117FF0639C70F2ED281E27318B9703BF8E33E889910E8F54A4857E3AEF7E76FE76CDFF9836E141F1720DECC800E3581DDAE87215EBBEA4D53433E354D7268F8F2CF45FC24D7A8A7FC3F51F93B6496ABC11DF6C2D404CFF3FB4457043C2ED5803D1AF8D7FCDF30141A7C7212D46A05C9BD15C5A715F21E544F7A5548931974920C4B918FB681DD6904BB5E06E12C08CB505CF5ECC908793395901F66611A05E285021D0FDA7B28996547BDAEE6EDF3C4F3E00FAF862E81D96986981872D42B8567305B759093637FF2CAEDB6818FF73BFB277F46BE9F87C626FEE8A5F42A346ADFF3FC3CF0A35E019A97F6FE'

# Для тестов выносим параметры наружу, чтобы их можно было взять тестами
login_url = 'https://web.yota.ru/login'  # Нужен для открытия в браузере
# для устройств свой ЛК
login_url_devices = 'https://lk.yota.ru/devices'
# Для мобильных номеров другой ЛК
login_url_mobile = 'https://web.yota.ru/login'
# login_url_mobile = 'https://ya.ru'
user_selectors_devices = {
                # 'chk_lk_page_js': "document.querySelector('form input[type=password]') == null",
                'chk_lk_page_js': "window.location.href=='https://lk.yota.ru/devices'",
                'chk_login_page_js': "document.querySelector('form input[type=password]') !== null",
                'login_clear_js': "document.querySelector('form input[id=username]').value=''",
                'login_selector': 'form input[id=username]',
                }
user_selectors_mobile = {
                # 'chk_lk_page_js': "document.querySelector('form input[type=password]') == null",
                'chk_lk_page_js': "window.location.href=='https://web.yota.ru/profile'",
                'chk_login_page_js': "document.querySelector('form input[type=password]') !== null",
                'login_clear_js': "document.querySelector('form input[id=username]').value=''",
                'login_selector': 'form input[id=username]',
                }


class browserengine(browsercontroller.BrowserController):
    def data_collector(self):
        if not self.login.startswith('9'):  # yota device
            self.do_logon(url=login_url_devices, user_selectors=user_selectors_devices)
            self.wait_params(params=[
                {'name': 'Balance', 'url_tag': ['finance/balance'], 'jsformula': "parseFloat(data.amount).toFixed(2)"},
                {'name': 'BlockStatus', 'url_tag': ['/product$'], 'jsformula': "data.status"},
                {'name': 'LicSchet', 'url_tag': ['/info$'], 'jsformula': "data.accountNumber"},
                {'name': 'TarifPlan', 'url_tag': ['/product$'], 'jsformula': "data.description"},
                {'name': 'TurnOff', 'url_tag': ['/product$'], 'jsformula': "data.remain"},
                {'name': 'TurnOffStr', 'url_tag': ['/product$'], 'jsformula': "data.remainType"},
                # {'name': 'BlockStatus', 'url_tag': ['devices/devices'], 'jsformula': "data.devices[0].productStatus == 'active' ? '' : data.devices[0].productStatus"},
                # {'name': 'TurnOff', 'url_tag': ['devices/devices'], 'jsformula': "data.devices[0].slider.currentProduct.remain+' '+data.devices[0].slider.currentProduct.remainString"},
            ])
        else:  # yota phone
            # Вход по sms так что если открыли страницу и не попали в ЛК - выходим
            self.page_goto(login_url_mobile)
            self.sleep(1)
            for _ in range(12):
                state_in = self.page_evaluate("window.location.href=='https://web.yota.ru/profile'")
                if state_in:
                    break
                if self.page_evaluate("document.querySelectorAll('form input[type=tel]').length>0"):
                    logging.info(f'Not in LK')
                    if self.page_evaluate("document.querySelector('form input[type=tel]').value==''"):
                        self.page_fill('form input[type=tel]', self.login)
                # if state_not_in: raise RuntimeError('Not in LK')
                self.sleep(5)
            else:
                raise RuntimeError('Not in LK by timeout')
            # self.do_logon(url=None, user_selectors=user_selectors_devices)
            self.sleep(5)
            self.wait_params(params=[
                {'name': 'Balance', 'url_tag': ['customer/profile$'], 'jsformula': "parseFloat(data.carrierProfile.balance).toFixed(2)"},
                {'name': 'BlockStatus', 'url_tag': ['customer/carrierProductsProfile'], 'jsformula': "data.currentProductConfiguration.products[0].status"},
                # {'name': 'LicSchet', 'url_tag': ['/info$'], 'jsformula': "data.accountNumber"},
                {'name': 'TarifPlan', 'url_tag': ['customer/carrierProductsProfile'], 'jsformula': "data.currentProductConfiguration.products[0].cost.defaultCost"},
                {'name': 'TurnOff', 'url_tag': ['customer/carrierProductsProfile'], 'jsformula': "Math.ceil((new Date(data.currentProductConfiguration.products[0].nextPayDateTime) - Date.now()) / 86400000);"},
                {'name': 'TurnOffStr', 'url_tag': ['customer/carrierProductsProfile'], 'jsformula': "data.currentProductConfiguration.products[0].nextPayDateTime.split('T')[0];"},
                {'name': 'Min', 'url_tag': ['customer/carrierProductsProfile'], 'jsformula': "data.currentProductConfiguration.products[0].resources.reduce((sum, res) => res.resourceType === 'VOICE' ? sum + res.characteristicsList.reduce((s, ch) => s + (ch.fixedValue?.accumulator?.value || 0), 0) : sum, 0);"},
                {'name': 'SMS', 'url_tag': ['customer/carrierProductsProfile'], 'jsformula': "data.currentProductConfiguration.products[0].resources.reduce((sum, res) => res.resourceType === 'MESSAGE' ? sum + res.characteristicsList.reduce((s, ch) => s + (ch.fixedValue?.accumulator?.value || 0), 0) : sum, 0);"},
                # {'name': 'Internet', 'url_tag': ['customer/carrierProductsProfile'], 'jsformula': "data.currentProductConfiguration.products[0].resources.reduce((sum, res) => res.resourceType === 'DATA' ? sum + res.characteristicsList.reduce((s, ch) => s + (ch.fixedValue?.accumulator?.value || 0), 0) : sum, 0);"},
                # {'name': 'BlockStatus', 'url_tag': ['devices/devices'], 'jsformula': "data.devices[0].productStatus == 'active' ? '' : data.devices[0].productStatus"},
                # {'name': 'TurnOff', 'url_tag': ['devices/devices'], 'jsformula': "data.devices[0].slider.currentProduct.remain+' '+data.devices[0].slider.currentProduct.remainString"},
            ])


def get_balance(login, password, storename=None, **kwargs):
    ''' На вход логин и пароль, на выходе словарь с результатами '''
    store.update_settings(kwargs)
    store.turn_logging()
    return browserengine(login, password, storename, plugin_name=__name__).main()


if __name__ == '__main__':
    print('This is module yota')
