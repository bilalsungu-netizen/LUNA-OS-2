# LUNA OS 2.0 Lite — M14 / SDK37 kaynak uyarlaması

Bu, flashlanabilir ROM veya tamamlanmış derleyici değildir. Kaynak yapılandırma uyarlamasının ilk parçasıdır. `luna/profile.json` önceki LUNA firmware analizlerindeki gerçek bölüm ölçülerini, hash'leri ve API seviyelerini taşır. ReCoreUI M14 profilinden alınan ekran/SSRM referansları ayrıca işaretlenmiştir. Android 17 MonsterROM motoru S26 donörü ve Exynos2100 kernel grubuna göre geliştirilmiştir. Bu bileşenler M14'e aktarılmaz.

GitHub'da boş bir depoya bu ZIP'in içeriğini (gizli `.github` dizini dahil) yükle. Actions > LUNA M14 Android 17 Source Adapter > Run workflow. Çıktı yalnızca yapılandırma dosyaları ve çözülmemiş değişkenleri içeren JSON'dur; büyük firmware indirme veya ROM derlemesi yoktur. Her çalıştırma upstream commit ve kaynak hash'lerini kaydeder. Oluşturulan shell dosyaları eksik alanlar tamamlanana kadar çalışmayı durdurur; mevcut upstream kaynak değiştirilmez.

Lisanslar: MonsterROM/UN1CA GPL-3.0; Salvo Giangreco ve devcore94 katkıları korunmalıdır. ReCoreUI KrrishJaat MIT lisanslı teknik referanstır. Bu paket üçüncü taraf motor kodunu dağıtmaz, kaynakları GitHub'dan alır ve lisansını çıktıya ekler.

Kaynaklar:
- https://github.com/devcore94/MonsterROM/blob/seventeen/BUILDING.md
- https://github.com/devcore94/MonsterROM/blob/seventeen/scripts/internal/gen_config_file.sh
- https://github.com/KrrishJaat/ReCoreUI/blob/8.5/objectives/m14x/m14x.sh
